"""
Generate docs/report.pdf (Azerbaijani written explanation).

Code listings are read directly from src/ and tests/, and benchmark
numbers are read from results/benchmark_results.csv, so the PDF always
matches the actual project files.

Requires Microsoft Edge or Google Chrome (used in headless mode to print
HTML to PDF).

Usage (from the project root):
    python docs\\build_report.py
"""

import ast
import base64
import csv
import html
import keyword
import re
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "report.pdf"
CSV_FILE = ROOT / "results" / "benchmark_results.csv"

BROWSERS = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]


# ---------------------------------------------------------------- helpers

TOKEN = re.compile(
    r'(?P<comment>#[^\n]*)'
    r'|(?P<string>"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|f?"[^"\n]*"|f?\'[^\'\n]*\')'
    r'|(?P<number>\b\d[\d_]*(?:\.\d+)?\b)'
    r'|(?P<name>\b[A-Za-z_]\w*\b)'
)
BUILTINS = {"len", "range", "list", "print", "isinstance", "int", "bool",
            "sum", "min", "max", "sorted", "enumerate", "open", "str"}


def highlight(source):
    """Very small Python syntax highlighter producing HTML spans."""
    out = []
    pos = 0

    for match in TOKEN.finditer(source):
        out.append(html.escape(source[pos:match.start()]))
        text = html.escape(match.group())
        kind = match.lastgroup

        if kind == "name":
            if keyword.iskeyword(match.group()):
                text = f'<span class="kw">{text}</span>'
            elif match.group() in BUILTINS:
                text = f'<span class="bi">{text}</span>'
        else:
            text = f'<span class="{kind[:3]}">{text}</span>'

        out.append(text)
        pos = match.end()

    out.append(html.escape(source[pos:]))
    return "".join(out)


def code_block(source, title=None):
    source = source.strip("\n")
    lines = source.split("\n")
    numbers = "\n".join(str(i) for i in range(1, len(lines) + 1))
    caption = f'<div class="code-title">{html.escape(title)}</div>' if title else ""
    return (f'<div class="code">{caption}<table><tr>'
            f'<td class="ln"><pre>{numbers}</pre></td>'
            f'<td><pre>{highlight(source)}</pre></td></tr></table></div>')


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def file_block(relative):
    return code_block(read(relative), relative)


def function_block(relative, *names):
    """Show only the given top-level functions/classes of a file."""
    source = read(relative)
    tree = ast.parse(source)
    parts = []

    for node in tree.body:
        node_names = {getattr(node, "name", None)}
        if isinstance(node, ast.Assign):
            node_names |= {getattr(t, "id", None) for t in node.targets}

        if node_names & set(names):
            parts.append(ast.get_source_segment(source, node))

    return code_block("\n\n\n".join(parts), f"{relative} (seçilmiş hissə)")


def image(relative):
    data = base64.b64encode((ROOT / relative).read_bytes()).decode()
    return f'<img src="data:image/png;base64,{data}" alt="{relative}">'


def load_benchmark():
    rows = []

    with open(CSV_FILE, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            rows.append({
                "algorithm": row["algorithm"],
                "size": int(row["dataset_size"]),
                "reps": int(row["repetitions"]),
                "avg": float(row["average_seconds"]) * 1000,
                "min": float(row["min_seconds"]) * 1000,
                "max": float(row["max_seconds"]) * 1000,
            })

    return rows


def count_tests():
    total = 0

    for path in (ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        total += sum(1 for node in ast.walk(tree)
                     if isinstance(node, ast.FunctionDef)
                     and node.name.startswith("test_"))

    return total


# ---------------------------------------------------------------- content

def benchmark_tables(rows):
    avg = {(r["algorithm"], r["size"]): r["avg"] for r in rows}
    sizes = sorted({r["size"] for r in rows})
    algorithms = list(dict.fromkeys(r["algorithm"] for r in rows))
    names = {"Built-in sorted()": "sorted() (daxili)"}

    main = "".join(
        f"<tr><td>{names.get(r['algorithm'], r['algorithm'])}</td>"
        f"<td class='num'>{r['size']:,}</td>"
        f"<td class='num'><b>{r['avg']:.3f}</b></td>"
        f"<td class='num'>{r['min']:.3f}</td>"
        f"<td class='num'>{r['max']:.3f}</td></tr>"
        for r in rows
    )

    small, large = sizes[0], sizes[-1]
    ratio = "".join(
        f"<tr><td>{names.get(a, a)}</td>"
        f"<td class='num'>{avg[(a, small)] / avg[('Counting Sort', small)]:.2f}×</td>"
        f"<td class='num'>{avg[(a, large)] / avg[('Counting Sort', large)]:.2f}×</td>"
        f"<td class='num'>{avg[(a, large)] / avg[(a, small)]:.1f}×</td></tr>"
        for a in algorithms
    )

    main_table = (
        "<table class='data'><tr><th>Alqoritm</th><th>n</th><th>Orta (ms)</th>"
        f"<th>Min (ms)</th><th>Maks (ms)</th></tr>{main}</table>"
    )
    ratio_table = (
        "<table class='data'><tr><th>Alqoritm</th>"
        f"<th>Counting Sort-a nisbətən ({small:,})</th>"
        f"<th>Counting Sort-a nisbətən ({large:,})</th>"
        f"<th>Artım {small:,} → {large:,}</th></tr>{ratio}</table>"
    )
    return main_table, ratio_table, avg, small, large


def build_html():
    rows = load_benchmark()
    reps = rows[0]["reps"]
    main_table, ratio_table, avg, small, large = benchmark_tables(rows)
    tests = count_tests()

    ms_vs_cs = [avg[("Merge Sort", s)] / avg[("Counting Sort", s)] for s in (small, large)]
    cs_growth = avg[("Counting Sort", large)] / avg[("Counting Sort", small)]
    ms_growth = avg[("Merge Sort", large)] / avg[("Merge Sort", small)]

    css = """
    @page { size: A4; margin: 18mm 17mm 18mm 17mm; }
    * { box-sizing: border-box; }
    body { font-family: "Segoe UI", "Calibri", Arial, sans-serif; font-size: 10.5pt;
           line-height: 1.5; color: #1d1d1f; }
    h1 { font-size: 21pt; margin: 0 0 4pt; color: #12355b; }
    h2 { font-size: 14.5pt; color: #12355b; border-bottom: 2px solid #12355b;
         padding-bottom: 3pt; margin: 20pt 0 8pt; break-after: avoid; }
    h3 { font-size: 12pt; color: #1f4e79; margin: 14pt 0 5pt; break-after: avoid; }
    p { margin: 4pt 0 7pt; text-align: justify; }
    ul, ol { margin: 3pt 0 8pt; padding-left: 18pt; }
    li { margin: 2pt 0; }
    code { font-family: Consolas, "Cascadia Mono", monospace; font-size: 9.5pt;
           background: #eef1f5; padding: 0 3px; border-radius: 3px; }
    .subtitle { color: #555; font-size: 11pt; margin-bottom: 10pt; }
    .meta { border: 1px solid #c9d3df; border-radius: 6px; padding: 8pt 12pt;
            background: #f6f8fb; margin: 10pt 0 14pt; }
    .meta td { padding: 2pt 10pt 2pt 0; }
    .page-break { break-before: page; }
    .part { font-size: 17pt; color: #12355b; margin: 0 0 6pt; }
    .note { border-left: 4px solid #2a6fdb; background: #eef4fd; padding: 6pt 10pt;
            margin: 8pt 0; border-radius: 0 4px 4px 0; }
    .warn { border-left: 4px solid #e07b39; background: #fdf3ec; padding: 6pt 10pt;
            margin: 8pt 0; border-radius: 0 4px 4px 0; }
    table.data { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt;
                 font-size: 9.8pt; break-inside: avoid; }
    table.data th { background: #12355b; color: white; text-align: left;
                    padding: 4pt 6pt; font-weight: 600; }
    table.data td { border-bottom: 1px solid #d5dbe3; padding: 3.5pt 6pt;
                    vertical-align: top; }
    table.data tr:nth-child(even) td { background: #f6f8fb; }
    td.num { text-align: right; font-variant-numeric: tabular-nums; }
    .code { border: 1px solid #d0d7de; border-radius: 6px; margin: 6pt 0 10pt;
            background: #f8f9fb; overflow: hidden; }
    .code-title { background: #e7ecf2; border-bottom: 1px solid #d0d7de;
                  font-family: Consolas, monospace; font-size: 8.8pt;
                  padding: 3pt 8pt; color: #333; font-weight: 600; }
    .code table { border-collapse: collapse; width: 100%; }
    .code pre { margin: 0; padding: 5pt 8pt; font-family: Consolas, "Cascadia Mono",
                monospace; font-size: 8.6pt; line-height: 1.42; white-space: pre-wrap; }
    .code td { vertical-align: top; padding: 0; }
    .code td.ln { width: 1%; background: #eef1f5; color: #8a94a0; text-align: right;
                  border-right: 1px solid #d0d7de; }
    .kw { color: #a626a4; font-weight: 600; } .str { color: #2f7d32; }
    .com { color: #7a8691; font-style: italic; } span.num { color: #b0540c; }
    .bi { color: #1f5fbf; }
    pre.out { background: #1e1e1e; color: #e6e6e6; padding: 6pt 10pt;
              border-radius: 6px; font-family: Consolas, monospace; font-size: 8.8pt;
              margin: 6pt 0 10pt; white-space: pre-wrap; break-inside: avoid; }
    img { width: 100%; border: 1px solid #e3e7ec; border-radius: 4px; margin: 4pt 0 8pt; }
    .qa { margin: 0 0 8pt; break-inside: avoid; }
    .qa .q { font-weight: 600; color: #12355b; }
    .two { display: flex; gap: 10pt; } .two > div { flex: 1; }
    """

    body = f"""
<h1>İmtahan ballarının sayma çeşidləməsi</h1>
<div class="subtitle">Mövzu 16 · Counting Sort · Python 3 · Fərdi layihə üzrə yazılı izah</div>

<div class="meta"><table>
<tr><td><b>Tələbə:</b></td><td>______________________________</td></tr>
<tr><td><b>Qrup:</b></td><td>______________________________</td></tr>
<tr><td><b>Fayllar:</b></td><td><code>exam_score_counting_sort.ipynb</code>, <code>src/</code>, <code>tests/</code>, <code>results/</code></td></tr>
</table></div>

<p class="part">I hissə. Qısa hesabat</p>

<h2>1. Məsələ</h2>
<p>0–100 aralığında olan tam ədəd imtahan ballarını <b>müqayisə etmədən</b>, sayma çeşidləməsi
(counting sort) ilə artan sıraya düzmək lazımdır. Tələblər bunlardır:</p>
<ol>
<li>hər balın neçə dəfə rast gəldiyini saxlayan <b>101 elementli siyahı</b> qurmaq;</li>
<li>bu siyahıdan çeşidlənmiş nəticəni almaq və <b><code>*</code> simvolları ilə histoqram</b> çap etmək;</li>
<li>10 000 və 100 000 bal üçün vaxtı <b>merge sort</b> və <b><code>sorted()</code></b> ilə müqayisə etmək.</li>
</ol>
<p>Yoxlama nümunəsi: <code>[90, 75, 90, 100, 60] → [60, 75, 90, 90, 100]</code>. Proqram bu nəticəni verir və bu nümunə testlərə daxil edilib.</p>

<h2>2. Seçilən struktur</h2>
<p>Əsas struktur <b><code>ScoreCounter</code></b> sinfidir. Onun daxilində 101 elementli
<code>_counts</code> siyahısı saxlanılır: <b>indeks balın özüdür, dəyər isə həmin balın neçə dəfə
rast gəldiyidir</b>. Məsələn, <code>_counts[90] == 2</code> o deməkdir ki, 90 balı iki tələbə alıb.
Siyahının uzunluğu 101-dir, çünki 0-dan 100-ə qədər (hər ikisi daxil) 101 mümkün bal var.</p>
<p>Bal əlavə etmək üçün heç bir müqayisə lazım deyil: <code>self._counts[score] += 1</code>.
Çeşidlənmiş nəticəni qurmaq üçün indekslərə 0-dan 100-ə qədər ardıcıl baxılır və hər bal öz sayı qədər nəticəyə yazılır.
İndekslər artan sırada olduğu üçün nəticə də avtomatik olaraq çeşidlənmiş alınır.</p>

<h2>3. Əsas əməliyyatların mürəkkəbliyi</h2>
<p><b>n</b> balların sayı, <b>k</b> isə mümkün balların sayıdır (k = 101).</p>
<table class="data">
<tr><th>Əməliyyat</th><th>Vaxt</th><th>Əlavə yaddaş</th></tr>
<tr><td><code>add(bal)</code>, <code>count(bal)</code></td><td>O(1)</td><td>O(1)</td></tr>
<tr><td><code>add_many(siyahı)</code></td><td>O(n)</td><td>O(1)</td></tr>
<tr><td><code>sorted_scores()</code> (counting sort)</td><td>O(n + k) = <b>O(n)</b>, çünki k = 101 sabitdir</td><td>O(n + k)</td></tr>
<tr><td><code>histogram()</code></td><td>O(n + k)</td><td>O(n + k)</td></tr>
<tr><td>Merge sort</td><td>O(n log n) bütün hallarda</td><td>O(n)</td></tr>
<tr><td><code>sorted()</code> (Timsort)</td><td>ən yaxşı halda O(n), orta və ən pis halda O(n log n)</td><td>O(n)</td></tr>
</table>

<h2>4. Ölçmə cədvəli</h2>
<p>Vaxt <code>time.perf_counter()</code> ilə ölçülüb. Məlumat <code>random.Random(42)</code> ilə yaradılıb,
yəni hər dəfə eyni ballar istifadə olunur. Hər alqoritm {reps} dəfə işə salınıb və orta vaxt götürülüb.
Üç alqoritmin nəticələrinin eyni olduğu da avtomatik yoxlanılıb. Vahid millisaniyədir (ms).</p>
{main_table}

<h2>5. Nəticə</h2>
<ul>
<li>Counting sort hər iki ölçüdə öz yazdığımız merge sort-dan təxminən
<b>{ms_vs_cs[0]:.0f}–{ms_vs_cs[1]:.0f} dəfə</b> sürətlidir. Hər ikisi Python-da yazıldığı üçün bu fərq birbaşa alqoritmin mürəkkəbliyindən irəli gəlir.</li>
<li>Məlumat 10 dəfə artanda counting sort-un vaxtı <b>{cs_growth:.1f} dəfə</b> artıb (O(n) üçün gözlənilən təxminən 10 dəfədir).
Merge sort-un vaxtı isə <b>{ms_growth:.1f} dəfə</b> artıb (O(n log n) üçün nəzəri olaraq təxminən 12,5 dəfə gözlənilir).</li>
<li><code>sorted()</code> counting sort-dan bir az sürətlidir, çünki C dilində yazılıb. Counting sort isə Python dövrü ilə işləyir
və hər balı yoxlayır. Big-O vaxtın necə <i>artdığını</i> göstərir, mütləq sürəti yox.</li>
<li>0–100 kimi kiçik və məhdud aralıq üçün counting sort ən uyğun alqoritmdir.</li>
</ul>
<p>Kodun düzgünlüyü <b>{tests} unittest testi</b> və notebook-dakı <code>assert</code> testləri ilə yoxlanılıb.
Testlərə boş siyahı, tək element, 0 və 100 balları, həmçinin yanlış giriş halları daxildir.</p>

<div class="note"><b>Süni intellektdən istifadə haqqında qeyd.</b> Bu layihənin hazırlanmasında süni intellekt
köməkçisindən (Anthropic Claude) istifadə edilmişdir: kodun yazılması, testlər, ölçmə proqramı, qrafiklər və
bu sənədin tərtibi zamanı. Kodun hər hissəsi bu sənədin II hissəsində ətraflı izah olunub.</div>

<!-- ============================================================ -->
<div class="page-break"></div>
<p class="part">II hissə. Ətraflı izah: kod necə yazılıb</p>

<h2>6. Layihənin strukturu</h2>
<table class="data">
<tr><th>Fayl</th><th>Nə edir</th></tr>
<tr><td><code>exam_score_counting_sort.ipynb</code></td><td>Təqdim olunan notebook: sinif, merge sort, <code>assert</code> testləri, müəllimin girişi üçün xana, vaxt ölçmə</td></tr>
<tr><td><code>src/score_counter.py</code></td><td><b>ScoreCounter</b> sinfi, yəni əsas struktur</td></tr>
<tr><td><code>src/counting_sort.py</code></td><td>Counting sort-un sinifsiz, sadə funksiya variantı</td></tr>
<tr><td><code>src/frequency_analysis.py</code></td><td>101 elementli tezlik siyahısı və histoqram funksiyaları</td></tr>
<tr><td><code>src/merge_sort.py</code></td><td>Müqayisə üçün öz yazdığımız merge sort</td></tr>
<tr><td><code>src/main.py</code></td><td>İnteraktiv proqram: istifadəçidən bal alır, çeşidləyir və histoqram çap edir</td></tr>
<tr><td><code>src/performance_test.py</code></td><td>Vaxt ölçmə proqramı. Nəticəni CSV faylına yazır</td></tr>
<tr><td><code>src/visualize_results.py</code></td><td>CSV-dən PNG qrafikləri qurur</td></tr>
<tr><td><code>tests/</code></td><td>{tests} unittest testi</td></tr>
</table>

<h2>7. ScoreCounter sinfi (əsas struktur)</h2>
{file_block("src/score_counter.py")}

<h3>Hər hissənin izahı</h3>
<ul>
<li><b><code>MIN_SCORE</code>, <code>MAX_SCORE</code></b> sinif sabitləridir. Aralıq dəyişsə, yalnız bu iki dəyəri dəyişmək kifayətdir.</li>
<li><b><code>__init__</code></b> <code>[0] * (100 + 1)</code> yazaraq 101 sıfırdan ibarət siyahı yaradır. <code>_size</code> ümumi bal sayını saxlayır.
İstəyə görə başlanğıc siyahı da qəbul edir: <code>ScoreCounter([90, 75])</code>.</li>
<li><b><code>_validate</code></b> yoxlama funksiyasıdır və iki şərti yoxlayır:
  <ol>
  <li>Bal <code>int</code> olmalıdır. <code>bool</code> isə ayrıca rədd edilir, çünki Pythonda <code>True</code> əslində <code>1</code>-dir
  (<code>bool</code> sinfi <code>int</code>-in alt sinfidir). Yoxlama olmasa, <code>True</code> 1 balı kimi sayılardı.</li>
  <li>Bal 0 ilə 100 arasında olmalıdır. Bu yoxlama <b>vacibdir</b>: Pythonda <code>_counts[-1]</code> xəta vermir, sonuncu elementə,
  yəni 100-ə müraciət edir. Yoxlama olmasa, <code>-1</code> balı səssizcə 100 kimi sayılardı. <code>101</code> isə <code>IndexError</code> verərdi.</li>
  </ol></li>
<li><b><code>add</code></b> əsas əməliyyatdır: <code>self._counts[score] += 1</code>. Burada heç bir müqayisə yoxdur, bal birbaşa indeks kimi işlədilir. Vaxtı O(1)-dir.</li>
<li><b><code>count</code></b> bir balın neçə dəfə rast gəldiyini O(1) vaxtda qaytarır.</li>
<li><b><code>frequencies</code></b> 101 elementli siyahının <b>surətini</b> (<code>list(...)</code>) qaytarır.
Belə olmasa, xaricdən siyahını dəyişmək mümkün olardı və <code>_size</code> ilə uyğunluq pozulardı (testdə yoxlanılır).</li>
<li><b><code>sorted_scores</code></b> counting sort-un ikinci mərhələsidir. 0-dan 100-ə qədər hər bal üçün
<code>[score] * say</code> siyahısı nəticəyə əlavə olunur. Məsələn, <code>[90] * 2 = [90, 90]</code>. Bal sırası artan olduğu üçün nəticə də çeşidlənmiş olur.</li>
<li><b><code>histogram</code></b> yalnız sayı 0-dan böyük olan ballar üçün sətir qurur. <code>f"{{score:3}}"</code> balı 3 simvol enində sağa düzləyir,
<code>'*' * say</code> isə ulduzları yaradır. Sətirlərin siyahı kimi qaytarılması onu test etməyi asanlaşdırır. <code>print_histogram</code> sadəcə bu sətirləri çap edir.</li>
<li><b><code>__len__</code></b> <code>len(counter)</code> yazmağa imkan verir.</li>
</ul>

<h3>Addım-addım nümunə: [90, 75, 90, 100, 60]</h3>
<table class="data">
<tr><th>Addım</th><th>Əməliyyat</th><th>Siyahıda dəyişən elementlər</th></tr>
<tr><td>1</td><td><code>add(90)</code></td><td><code>_counts[90] = 1</code></td></tr>
<tr><td>2</td><td><code>add(75)</code></td><td><code>_counts[75] = 1</code></td></tr>
<tr><td>3</td><td><code>add(90)</code></td><td><code>_counts[90] = 2</code></td></tr>
<tr><td>4</td><td><code>add(100)</code></td><td><code>_counts[100] = 1</code></td></tr>
<tr><td>5</td><td><code>add(60)</code></td><td><code>_counts[60] = 1</code></td></tr>
<tr><td>6</td><td><code>sorted_scores()</code>: 0 → 100</td><td>0…59: boş · 60 → [60] · 75 → [75] · 90 → [90, 90] · 100 → [100]</td></tr>
<tr><td></td><td><b>Nəticə</b></td><td><code>[60, 75, 90, 90, 100]</code> ✔</td></tr>
</table>
<pre class="out">EXAM SCORE HISTOGRAM
-----------------------------------
 60 | *
 75 | *
 90 | **
100 | *</pre>

<h2>8. Counting sort funksiyası (sinifsiz variant)</h2>
<p>Eyni alqoritm sinifsiz, tək funksiya şəklində də yazılıb. Vaxt ölçmələrində bu funksiya istifadə olunur.</p>
{file_block("src/counting_sort.py")}
<ul>
<li>Boş giriş üçün dərhal <code>[]</code> qaytarılır.</li>
<li><b>1-ci mərhələ (sayma):</b> hər bal yoxlanılır və <code>frequency[score] += 1</code> edilir. Vaxtı O(n)-dir.</li>
<li><b>2-ci mərhələ (qurma):</b> 101 indeksdən keçilir və hər bal <code>extend</code> ilə nəticəyə əlavə olunur. Vaxtı O(n + k)-dir.</li>
<li>Funksiya <b>yeni siyahı</b> qaytarır və giriş siyahısını dəyişmir.</li>
</ul>

<h2>9. Tezlik siyahısı və histoqram</h2>
{file_block("src/frequency_analysis.py")}
<p><code>build_frequency_array</code> counting sort-un birinci mərhələsini ayrıca funksiya kimi təqdim edir və 101 elementli siyahını qaytarır.
<code>print_histogram</code> həmin siyahıdan ulduzlu histoqram çap edir. Hesablama ilə çapın ayrı funksiyalarda olması kodu daha oxunaqlı edir.</p>

<h2>10. Merge sort (müqayisə üçün)</h2>
{file_block("src/merge_sort.py")}
<ul>
<li><b><code>merge_sort</code></b> "böl və idarə et" prinsipi ilə işləyir. Siyahının uzunluğu 1 və ya 0 olanda o artıq çeşidlənmiş sayılır (rekursiyanın bazası).
Əks halda siyahı ortadan iki yerə bölünür, hər yarı rekursiv çeşidlənir və sonra birləşdirilir.</li>
<li><b><code>merge</code></b> iki göstərici (<code>i</code>, <code>j</code>) ilə işləyir. Hər addımda iki yarının kiçik elementi götürülür.
Yarılardan biri bitəndə digərinin qalan hissəsi <code>extend</code> ilə nəticəyə əlavə olunur.</li>
<li><code>&lt;=</code> işarəsi bərabər elementlərdə sol yarının elementini əvvəl götürür. Bu, alqoritmi <b>sabit (stable)</b> edir.</li>
<li>Rekursiyanın dərinliyi təxminən log₂ n-dir, hər səviyyədə isə bütün n element birləşdirilir. Ona görə vaxt O(n log n)-dir.
Kəsiklər (<code>scores[:middle]</code>) yeni siyahı yaratdığı üçün əlavə yaddaş O(n)-dir.</li>
</ul>
<pre class="out">[90, 75, 90, 100, 60]
├─ [90, 75]            → [90] + [75]          → merge → [75, 90]
└─ [90, 100, 60]       → [90] + [100, 60]
                          [100, 60] → [100] + [60] → merge → [60, 100]
                        → merge([90], [60, 100]) → [60, 90, 100]
merge([75, 90], [60, 90, 100]) → [60, 75, 90, 90, 100]</pre>

<h2>11. İnteraktiv proqram: müəllimin yeni girişi</h2>
{file_block("src/main.py")}
<ul>
<li><b><code>parse_scores</code></b> mətni ədədlərə çevirir. Vergül boşluqla əvəz olunur, sonra <code>split()</code> edilir.
Ona görə <code>90, 75 90</code> yazılışı da qəbul olunur. Ədəd olmayan söz (<code>abc</code>) aydın bir xəta mesajı verir.</li>
<li><code>"\\ufeff"</code> (BOM) simvolu silinir. PowerShell-də mətn borudan (pipe) ötürüləndə bu görünməz simvol sətrin əvvəlinə əlavə oluna bilir.</li>
<li>Heç nə yazılmadan Enter basılarsa, tapşırıqdakı nümunə <code>[90, 75, 90, 100, 60]</code> istifadə olunur.</li>
<li><code>try / except ValueError</code> sayəsində yanlış giriş proqramı dayandırmır, sadəcə xəta mesajı çap olunur.</li>
</ul>
<pre class="out">PS&gt; python src\\main.py
Enter exam scores (0-100) separated by spaces or commas.
Press Enter for the example [90, 75, 90, 100, 60]: 85, 72 0 100 72

Original scores: [85, 72, 0, 100, 72]
Sorted scores:   [0, 72, 72, 85, 100]
...
PS&gt; python src\\main.py          (giriş: 50 150)
Error: Scores must be between 0 and 100.</pre>

<h2>12. Testlər</h2>
<p>Hər əsas funksiya üçün ən azı 3 test yazılıb, o cümlədən sərhəd halları. Ümumilikdə <b>{tests}</b> unittest testi var.
Notebook-da isə eyni yoxlamalar sadə <code>assert</code> ifadələri ilə təkrarlanır.</p>
<table class="data">
<tr><th>Funksiya</th><th>Testlər (nümunə)</th></tr>
<tr><td><code>ScoreCounter</code></td><td>tapşırıq nümunəsi, boş struktur, tək bal, <code>count</code>, 101 uzunluq, histoqram, surət qaytarılması, yanlış giriş</td></tr>
<tr><td><code>counting_sort</code></td><td>tapşırıq nümunəsi, boş, tək element, təkrarlar, 0 və 100, mənfi, &gt;100, kəsr, bool</td></tr>
<tr><td><code>build_frequency_array</code></td><td>boş, tək bal, təkrarlar, eyni ballar, 0 və 100, uzunluq həmişə 101, tam siyahı müqayisəsi, yanlış giriş</td></tr>
<tr><td><code>merge_sort</code> / <code>merge</code></td><td>tapşırıq nümunəsi, boş, tək element, tərs sıralı, girişin dəyişməməsi, <code>merge</code></td></tr>
</table>
{function_block("tests/test_score_counter.py", "TestScoreCounter")}

<h2>13. Vaxt ölçmə proqramı</h2>
{function_block("src/performance_test.py", "generate_scores", "ALGORITHMS", "time_algorithm", "verify_results")}
<ul>
<li><b><code>generate_scores</code></b> öz <code>random.Random(seed)</code> obyektini yaradır. Eyni seed həmişə eyni məlumatı verir, ona görə ölçmələr təkrarlana bilir.</li>
<li><b><code>time_algorithm</code></b> hər təkrarda məlumatın <b>yeni surəti</b> (<code>list(scores)</code>) üzərində işləyir.
Vaxt yalnız alqoritmin çağırışı ətrafında ölçülür. <code>perf_counter()</code> Pythonda vaxt ölçmək üçün ən dəqiq saatdır.</li>
<li><b><code>verify_results</code></b> üç alqoritmin nəticəsi eyni deyilsə xəta verir. Bu, səhv alqoritmin "sürətli" görünməsinin qarşısını alır.</li>
<li>Bir neçə dəfə təkrar edib orta götürmək təsadüfi kənarlaşmaların (fon prosesləri, keş) təsirini azaldır.</li>
</ul>

<h2>14. Ölçmə nəticələri</h2>
{main_table}
{ratio_table}
<p>Hər iki qrafikdə vaxt oxu <b>loqarifmik</b> şkaladadır. Merge sort digərlərindən on dəfələrlə yavaş olduğu üçün adi şkalada qısa sütunlar görünməzdi.</p>
{image("results/algorithm_comparison.png")}
{image("results/scaling_comparison.png")}
<div class="warn">Vaxt nəticələri kompüterdən və Python versiyasından asılıdır. Proqram yenidən işə salınanda rəqəmlər bir qədər fərqli ola bilər, amma alqoritmlər arasındakı nisbət eyni qalır.
Notebook-dakı counting sort <code>ScoreCounter</code> sinfi vasitəsilə işləyir. O, hər bal üçün <code>add()</code> metodunu çağırdığına görə yuxarıdakı funksiya variantından bir qədər yavaş ola bilər.</div>

<h2>15. Mürəkkəbliyin ətraflı təhlili</h2>
<h3>Niyə counting sort O(n + k)-dir?</h3>
<p>Sayma mərhələsində n balın hər birinə bir dəfə baxılır, bu O(n)-dir. Qurma mərhələsində isə bütün k = 101 bal yoxlanılır,
hətta sayı 0 olanlar da, və nəticəyə ümumilikdə n element yazılır. Bu da O(n + k)-dir.
Hər iki termin vacibdir. Əgər aralıq çox böyük olsaydı (məsələn, 0–1 000 000) və cəmi 10 bal olsaydı, bir milyon xananı yoxlamaq lazım gələrdi.</p>
<h3>0–100 aralığının təsiri</h3>
<ul>
<li>k = 101 <b>sabitdir</b>, ona görə O(n + 101) = <b>O(n)</b>. Alqoritm tələbə sayına görə xətti işləyir.</li>
<li>Tezlik siyahısı həmişə 101 elementdir, yəni sayğac üçün yaddaş O(1)-dir.</li>
<li>n çox kiçik olanda 101 addımlıq yoxlama hiss olunur, amma 10 000 və 100 000 bal üçün bu xərc əhəmiyyətsizdir.</li>
<li>100 000 balda hər bal təxminən 1 000 dəfə təkrarlanır. Counting sort təkrarları əlavə xərc olmadan emal edir.</li>
</ul>
<h3>Müqayisə cədvəli</h3>
<table class="data">
<tr><th>Xüsusiyyət</th><th>Counting sort</th><th>Merge sort</th><th>sorted()</th></tr>
<tr><td>Yanaşma</td><td>Müqayisəsiz (sayma)</td><td>Müqayisəli, böl və idarə et</td><td>Müqayisəli, adaptiv hibrid (Timsort)</td></tr>
<tr><td>Ən yaxşı hal</td><td>O(n + k)</td><td>O(n log n)</td><td>O(n)</td></tr>
<tr><td>Orta hal</td><td>O(n + k)</td><td>O(n log n)</td><td>O(n log n)</td></tr>
<tr><td>Ən pis hal</td><td>O(n + k)</td><td>O(n log n)</td><td>O(n log n)</td></tr>
<tr><td>Bu layihədə (k = 101)</td><td><b>O(n)</b></td><td>O(n log n)</td><td>O(n log n)</td></tr>
<tr><td>Əlavə yaddaş</td><td>O(n + k)</td><td>O(n)</td><td>O(n)</td></tr>
<tr><td>Sabitlik</td><td>Tətbiq olunmur (ədədləri yenidən qurur)</td><td>Bəli</td><td>Bəli (zəmanətli)</td></tr>
<tr><td>Giriş tələbi</td><td>Məhdud aralıqda tam ədədlər</td><td>İstənilən müqayisə olunan dəyərlər</td><td>İstənilən müqayisə olunan dəyərlər</td></tr>
<tr><td>Yazıldığı dil</td><td>Python</td><td>Python</td><td>C (CPython)</td></tr>
</table>
<p>Müqayisəli çeşidləmələr (merge sort, <code>sorted()</code>) ümumi halda Ω(n log n) müqayisədən az iş görə bilməz.
Counting sort elementləri müqayisə etmədiyi üçün bu aşağı sərhədə tabe deyil. Bunun qiyməti isə odur ki, o yalnız məhdud aralıqdakı tam ədədlər üçün işləyir.</p>

<h2>16. Təqdimatda verilə biləcək suallar</h2>
<div class="qa"><div class="q">Niyə siyahı 101 elementlidir, 100 yox?</div>
Çünki 0-dan 100-ə qədər, hər ikisi daxil olmaqla, 101 mümkün bal var. İndekslər 0…100-dür.</div>
<div class="qa"><div class="q">"Müqayisə yoxdur" nə deməkdir?</div>
Bal heç vaxt başqa balla müqayisə edilmir (<code>a &lt; b</code> yoxdur). Bal siyahının indeksi kimi istifadə olunur: <code>say[bal] += 1</code>.
Sıranı indekslərin özü verir. Koddakı yeganə müqayisələr yoxlama üçündür (0 ≤ bal ≤ 100), çeşidləmə üçün deyil.</div>
<div class="qa"><div class="q">True niyə rədd olunur?</div>
Pythonda <code>bool</code> <code>int</code>-in alt sinfidir və <code>True == 1</code>. Yoxlama olmasa, <code>True</code> 1 balı kimi sayılardı.</div>
<div class="qa"><div class="q">Mənfi bal yoxlanılmasaydı nə olardı?</div>
<code>say[-1]</code> Pythonda siyahının sonuncu elementidir, yəni 100. Mənfi bal xəta vermədən səhv yerə yazılardı. Ona görə aralıq yoxlaması vacibdir.</div>
<div class="qa"><div class="q">sorted() niyə counting sort-dan sürətlidir, halbuki O(n log n)-dir?</div>
<code>sorted()</code> C dilində yazılıb və hər element üçün xərci çox azdır. Bizim kod Python dövründə işləyir və hər balı yoxlayır.
Big-O sabit əmsalları göstərmir. Eyni dildə yazılmış merge sort ilə müqayisədə isə counting sort xeyli sürətlidir.</div>
<div class="qa"><div class="q">Merge sort-da &lt;= niyə yazılıb, &lt; yox?</div>
Bərabər elementlərdə sol yarının elementi əvvəl götürülür, yəni bərabər elementlərin ilkin sırası qorunur (sabitlik).</div>
<div class="qa"><div class="q">frequencies() niyə surət qaytarır?</div>
Daxili siyahı xaricdən dəyişdirilə bilməsin deyə. Bu, inkapsulyasiyadır.</div>
<div class="qa"><div class="q">Niyə perf_counter() və niyə bir neçə təkrar?</div>
<code>perf_counter()</code> yüksək dəqiqlikli və monoton saatdır. Bir ölçmə təsadüfən yavaş ola bilər, ona görə orta götürülür.</div>
<div class="qa"><div class="q">Aralıq 0–1 000 000 olsaydı?</div>
k çox böyük olardı: yaddaş və qurma vaxtı k-ya görə artardı. Az sayda bal üçün counting sort sərfəli olmazdı.</div>

<h2>17. Necə işə salmaq (Windows PowerShell)</h2>
<pre class="out">cd C:\\path\\to\\exam-score-counting-sort
python -m pip install -r requirements.txt      # yalnız qrafiklər üçün (matplotlib)

python src\\main.py                             # interaktiv proqram
python -m unittest discover -s tests -v         # bütün testlər
python src\\performance_test.py                 # vaxt ölçmə → results\\benchmark_results.csv
python src\\visualize_results.py                # qrafiklər → results\\*.png
python docs\\build_report.py                    # bu PDF-i yenidən yaratmaq</pre>
<p>Notebook-u açmaq üçün VS Code-da <code>exam_score_counting_sort.ipynb</code> faylını açıb "Run All" düyməsini basmaq kifayətdir
(Jupyter genişlənməsi və <code>ipykernel</code> lazımdır). Müəllimin yeni girişi 5-ci bölmədəki <code>teacher_scores</code> siyahısına yazılır.</p>
"""

    return f"<!DOCTYPE html><html lang='az'><head><meta charset='utf-8'><title>Counting Sort — yazılı izah</title><style>{css}</style></head><body>{body}</body></html>"


def find_browser():
    for path in BROWSERS:
        if path.exists():
            return path
    raise FileNotFoundError("Microsoft Edge or Google Chrome is required to build the PDF.")


def main():
    browser = find_browser()

    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / "report.html"
        html_path.write_text(build_html(), encoding="utf-8")

        subprocess.run([
            str(browser), "--headless", "--disable-gpu", "--no-pdf-header-footer",
            f"--user-data-dir={Path(tmp) / 'profile'}",
            f"--print-to-pdf={OUTPUT}", html_path.as_uri(),
        ], check=True, capture_output=True, timeout=120)

    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
