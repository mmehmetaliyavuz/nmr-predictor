"""NMR Lab / Gradio — GPL-3.0-only."""
import os
from pathlib import Path
import gradio as gr
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors
from engine import run_prediction, table_rows, spectrum, export_csv, diagram, SOURCE, ATTRIBUTION, DATA_LICENSE, SOLVENTS, FIELDS, model

ROOT=Path(__file__).resolve().parent
EMPTY="<div style='padding:32px;text-align:center;color:#617687'>Bir molekül girip Tahmin et düğmesine basın.</div>"

def predict(mode, smiles, molblock, nucleus, solvent, pooled):
    try:
        mol,result=run_prediction(smiles if mode=="SMILES" else molblock, mode, nucleus, solvent, pooled)
        rows=table_rows(result)
        canonical=Chem.MolToSmiles(mol,isomericSmiles=True)
        n=len(result["data"]); missing=len(result["unsupported"]); total=n+missing
        filled=sum(r["method"]=="pooled_environment" for r in result["data"])
        summary=(f"**{n}/{total} atom eşleşti**  ·  {len(rows)} atom/bağlı-H grubu  ·  "
                 f"{missing} desteklenmeyen atom  ·  {filled} tüm çözücülerden tahmin\n\n"
                 f"Formül: **{rdMolDescriptors.CalcMolFormula(mol)}** · Ortalama mol kütlesi: **{Descriptors.MolWt(mol):.2f} g/mol**\n\n"
                 f"**SMILES:** `{canonical}`\n\n"
                 "Turuncu pikler seçilen çözücüye özgü olmayan tahminlerdir. Tabloda bir hücre seçerek bağlı atomu vurgulayın.")
        unsupported=[]
        for i in result["unsupported"]:
            a=result["mol_with_h"].GetAtomWithIdx(i)
            parent=a.GetNeighbors()[0].GetIdx()+1 if nucleus=="1H" and a.GetDegree() else i+1
            unsupported.append(f"{a.GetSymbol()}{i+1} (bağlı atom {parent})")
        if unsupported: summary+="\n\n**Tahmin verilmeyenler:** "+", ".join(unsupported)
        return diagram(mol),spectrum(rows,nucleus,solvent),rows,summary,export_csv(result,canonical),{"molblock":Chem.MolToMolBlock(mol),"rows":rows}
    except Exception as exc:
        msg=str(exc).replace("<","&lt;").replace(">","&gt;")
        return EMPTY,None,[],f"**Tahmin yapılamadı.** {msg}",None,None

def select_atom(state, evt: gr.SelectData):
    if not state or not isinstance(evt.index,(tuple,list)): return EMPTY
    row=int(evt.index[0])
    if row<0 or row>=len(state["rows"]): return gr.skip()
    m=Chem.MolFromMolBlock(state["molblock"])
    return diagram(m,[int(state["rows"][row][1])-1])

theme=gr.themes.Soft(primary_hue="teal",neutral_hue="slate",font=["Inter","Arial","sans-serif"])
with gr.Blocks(title="NMR Lab | Mehmet Ali Yavuz",theme=theme,css=(ROOT/"style.css").read_text(),js=(ROOT/"sketcher.js").read_text(),analytics_enabled=False,delete_cache=(3600,3600)) as demo:
    gr.HTML("<div id='hero'><h1>NMR Lab</h1><p>¹H / ¹³C kimyasal kayma tahmini · nmrshiftdb2 deneysel referansları</p></div>")
    with gr.Row():
        with gr.Column(scale=4,elem_id="inputcard"):
            gr.Markdown("### Molekül")
            mode=gr.Radio(["SMILES","Çizim"],value="SMILES",label="Giriş yöntemi")
            smiles=gr.Textbox(value="CCOC(C)=O",label="SMILES",placeholder="Örn. CCC(=O)O",lines=2)
            with gr.Row():
                examples=gr.Dropdown(choices=[("Etil asetat","CCOC(C)=O"),("Etanol","CCO"),("Aseton","CC(=O)C"),("Toluen","Cc1ccccc1"),("Benzen","c1ccccc1")],label="Örnek molekül",value="CCOC(C)=O")
            sketch=gr.HTML((ROOT/"sketcher.html").read_text(),visible=False)
            molblock=gr.Textbox(visible=False,value="")
            gr.Markdown("### Tahmin ayarları")
            nucleus=gr.Radio([("¹H NMR","1H"),("¹³C NMR","13C")],value="1H",label="Çekirdek")
            solvent=gr.Dropdown(SOLVENTS,value="CDCl3",label="Çözücü")
            pooled=gr.Checkbox(value=True,label="Eksik bölgeleri tüm çözücülerin referanslarıyla doldur")
            go=gr.Button("Tahmin et",variant="primary",elem_id="primary-btn")
            gr.Markdown("**Önemli:** Bor içeren yapılar, iyonlar, radikaller ve bazı elementler bu modelde desteklenmez. Çizim temel bağ düzenleyicisidir; stereo yapılar için izomerik SMILES kullanın.")
        with gr.Column(scale=7,elem_id="outputcard"):
            gr.Markdown("### NMR sonuçları")
            status=gr.Markdown("Tahmin için bir yapı girin.")
            chart=gr.Plot(label="İnteraktif çubuk spektrumu")
            molecule=gr.HTML(EMPTY,label="Atom numaralı molekül")
            table=gr.Dataframe(headers=FIELDS,datatype=["str","str","number","number","number","number","str","number","number"],interactive=False,wrap=True,label="Atom eşleştirmeleri")
            download=gr.File(label="CSV indir",interactive=False)
            state=gr.State(None)
    with gr.Accordion("Yöntem, sınırlar ve lisans",open=False):
        gr.Markdown(f"""**Motor:** Değiştirilmemiş MoleditPy nmrshiftdb2 [v4.2.0]({SOURCE}), RDKit 2026.03.6. Eşleşmeler tam stereoyapı veya 4–2 bağ yarıçaplı çevrelerden alınır. Min/max deneysel referans aralığıdır; güven aralığı değildir. Pooled sonuçlar seçili çözücüye özgü değildir. Model C–H protonlarını aynı karbon üzerinde gruplar; OH/NH/SH ve diastereotopik proton ayrımı yoktur. Çubuk spektrumu J splitting, gerçek J değerleri veya deneysel şiddetleri göstermez; ¹³C çubuk yüksekliği normalize edilmiştir.

**Veri:** {ATTRIBUTION} [Veri tabanı lisansı]({DATA_LICENSE}). Yazılım GPL-3.0-only; kaynak kodu ve yeniden oluşturma betikleri pakete dahildir. [Orijinal depo]({SOURCE}). Bu araç araştırma/öğrenme amaçlıdır; deneysel karakterizasyonu ikame etmez.

**Gizlilik:** Yerel çalışmada molekül üçüncü taraf tahmin API'sine gönderilmez. Bir sunucuda çalıştırıldığında girdiler o sunucuya iletilir; yayımlanmamış yapılar için yerel çalıştırın.""")
    mode.change(lambda x:(gr.update(visible=x=="SMILES"),gr.update(visible=x=="SMILES"),gr.update(visible=x=="Çizim")),[mode],[smiles,examples,sketch])
    examples.change(lambda x:x,[examples],[smiles])
    go.click(predict,[mode,smiles,molblock,nucleus,solvent,pooled],[molecule,chart,table,status,download,state],
        js="(mode, smiles, mol, nucleus, solvent, pooled) => [mode, smiles, mode === 'Çizim' ? (window.nmrGetMolBlock?.() || '') : mol, nucleus, solvent, pooled]",api_name="predict")
    table.select(select_atom,[state],[molecule])
if __name__=="__main__":
    model() # Check pinned model and dataset before accepting requests.
    demo.queue(default_concurrency_limit=2,max_size=32).launch(server_name=os.getenv("GRADIO_SERVER_NAME","0.0.0.0" if os.getenv("SPACE_ID") else "127.0.0.1"),server_port=int(os.getenv("PORT","7860")),show_error=True)
