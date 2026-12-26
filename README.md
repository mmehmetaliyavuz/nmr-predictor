---
title: NMR Lab
emoji: 🧪
colorFrom: green
colorTo: blue
sdk: gradio
sdk_version: 5.49.1
python_version: "3.12"
app_file: app.py
license: gpl-3.0
---

# NMR Lab — Mehmet Ali Yavuz

Türkçe, açık kaynaklı web uygulaması. MoleditPy nmrshiftdb2 v4.2.0 Python/RDKit tahmin motorunu **değiştirmeden** kullanır. Tahmin verisi elde edilemeyen atomlara sahte değer atanmaz.

## Yerel çalıştırma (ücretsiz)

Python 3.12 önerilir. Terminalde proje dizinine geçin:

```bash
python -m venv .venv
source .venv/bin/activate  # macOS / Linux; Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Tarayıcıdan http://localhost:7860 adresini açın. İnternet bağlantısı yalnızca başlangıçta paketlerin yüklenmesi için gerekir. Kullanıcının molekülünü üçüncü taraf tahmin API'sine göndermez. Yerelde yalnızca 127.0.0.1 üzerinde çalışır; Hugging Face Space ortamında 0.0.0.0 kullanılır.

## Kullanım

1. SMILES girin veya Çizim seçeneğinde atomlar ve bağlar oluşturun. Bir atom seçiliyken boş alana tıklamak bağlı atom ekler; iki atomu seçerek bağlayın; aynı atoma tıklayarak seçimi kaldırın. Bağ derecesi seçimiyle mevcut bağı güncelleyebilirsiniz.
2. Çekirdek ve çözücü seçin, Tahmin et'e basın.
3. Spektrumda piklerin üstüne gelin, yakınlaştırın; tablodan satırdaki herhangi bir hücreyi seçmek 2D yapıda bağlı atomu vurgular. Atom numaraları 1'den başlar. ¹H için örtük H atomları eklenir, yapıdaki bağlı karbon numarasıyla eşleştirilir.
4. CSV'yi indirin. Dosya modelin verdiği her atom tahminini, referans aralığını, referans molekül sayısını, yarıçapı, eşleşmeyi, desteklenmeyen atomları ve lisans atfını taşır.

## Bilimsel sınırlamalar

- Model tam stereoyapı veya 4, 3, 2 bağ yarıçapındaki çevreler üzerinden deneysel veriyle eşleştirme yapar. On çözücü; tüm çözücülerden boşluk doldurma isteğe bağlıdır ve ayrı işaretlenir.
- Bor dahil desteklenmeyen elementler, formal yüklü moleküller, radikaller, çok parçalı yapılar reddedilir. 256 ağır atom sınırı vardır. Çizim aracı temel düzeyde (nötr atomlar, tek/çift/üçlü bağ) çalışır; stereo yapı için izomerik SMILES kullanın.
- Her karbona bağlı protonlar aynı kayma değerini alır; diastereotopik H ayrımı ve değişebilir OH/NH/SH protonları modellenmez.
- Spektrum bir chemical-shift çubuk grafiğidir; J coupling, multiplicity, çizgi genişliği veya deneysel pik şiddeti tahmin edilmez. 1H yükseklikleri atanan proton sayısı, 13C yükseklikleri eşit ve normalize edilmiştir. Aynı ppm'ye gelen pikler birleşir; bu tek başına kimyasal eşdeğerlik kanıtı değildir.
- Min/max deneysel referans aralığı, istatistiksel güven aralığı değildir. Eksik tahminler özellikle yeni, nadir ve büyük moleküllerde olabilir. Kaynak projenin bağımsız validasyonunda CDCl3 1H MAE 0.130 ppm, 13C MAE 1.675 ppm (yalnızca eşleşen hedefler) ve kapsam sırasıyla %49.6 / %45.5'tir. Pooled sonuçlar çözücüye özel değildir.
- Her zaman deneysel verilerle doğrulayın.

## GitHub Pages ve hosting

GitHub Pages statik HTML/CSS/JS sunar, native Python RDKit çalıştırmaz. RDKit.js tam Python API'sinin eşdeğeri olmadığından bu motorun tarayıcıya doğrudan taşınması doğrulanmamıştır. Bu sürüm gerçek RDKit motorunu Gradio ile sunar. GitHub deposu kaynak kodu, testler ve isteğe bağlı Pages bağlantı sayfası içindir.

**GitHub deposu:** `mmehmetaliyavuz/nmr-predictor`.

- GitHub: Pages kullanmak için Settings > Pages altında main branch /(root) klasörünü seçin. `config.js` içinde gerçek Space URL'sini tanımlayın. Pages tek başına tahmin yapmaz.
- Hugging Face: yeni Gradio Space açıp aynı dosyaları repo köküne aktarın. README front matter SDK ve giriş dosyasını tanımlar. CPU Basic yeterlidir; güncel HF dokümanına göre CPU saatlik ücreti sıfır olsa da yeni Gradio/Docker Space açmak ücretli plan gerektirir. Bu nedenle yeni Space'in tamamen ücretsiz olacağını varsaymayın. Hiçbir ücretli plan satın alınmamalıdır. Alternatif: yerel kullanım.
- Sunucuda kullanıcı molekülü sunucuya gönderilir; yerel çalışma hassas yapılar için daha güvenlidir.

## Kaynak, lisans ve veri

Yeni uygulama: GPL-3.0-only (LICENSE). Orijinal kod, veriler, telif/lisans bildirimleri, provenance ve yeniden üretim betikleri değiştirilmeden `upstream-v4.2.0.zip` içinde yer alır. İlk çalıştırmada arşiv SHA-256 doğrulamasından sonra `upstream/nmr_predicator_nmrshiftdb2/` içine açılır. Orijinal v4.2.0 ZIP SHA-256: `1108a9dbcb5f5c6c5742f44c0a3243a22dafbdf3dde9c598c76a643fb2774184`. Model yüklenirken iki index dosyası provenance SHA-256 değerleriyle doğrulanır.

- MoleditPy NMR predictor: © 2026 Hiromichi Yokoyama and contributors. [v4.2.0](https://github.com/HiroYokoyama/moleditpy_nmr_predicator_nmrshiftdb2/releases/tag/v4.2.0).
- Contains information from nmrshiftdb2 (www.nmrshiftdb.org), which is made available here under the nmrshiftdb2 Database License.
- [Database License](https://nmrshiftdb.nmr.uni-koeln.de/nmrshiftdbhtml/nmrshiftdb2datalicense.txt); data and derivative indices remain separately licensed. Preserve the complete data license, attribution, provenance and transformation source when redistributing; see upstream LICENSING.md.
- RDKit, Gradio, Plotly and other installed dependencies retain their own licenses.
- Sources for hosting: [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages), [HF Spaces](https://huggingface.co/docs/hub/spaces-overview).

## Tests

```bash
python -m unittest discover -s . -p "test_*.py" -v
```
