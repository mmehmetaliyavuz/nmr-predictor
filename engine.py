"""NMR Lab adapter (GPL-3.0-only); calls unmodified MoleditPy v4.2.0."""
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import csv, hashlib, json, tempfile, math, zipfile
from functools import lru_cache
from rdkit import Chem, rdBase
from rdkit.Chem import rdDepictor, rdMolDescriptors, Descriptors
from rdkit.Chem.Draw import rdMolDraw2D
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / "upstream" / "nmr_predicator_nmrshiftdb2"
SOURCE = "https://github.com/HiroYokoyama/moleditpy_nmr_predicator_nmrshiftdb2/releases/tag/v4.2.0"
DATA_LICENSE = "https://nmrshiftdb.nmr.uni-koeln.de/nmrshiftdbhtml/nmrshiftdb2datalicense.txt"
ATTRIBUTION = "Contains information from nmrshiftdb2 (www.nmrshiftdb.org), which is made available here under the nmrshiftdb2 Database License."
SOLVENTS = ["CDCl3", "DMSO-d6", "CD3OD", "D2O", "Acetone-d6", "C6D6", "Pyridine-d5", "THF-d8", "CD3CN", "CCl4"]
FIELDS = ["Atomlar", "Bağlı atomlar", "δ (ppm)", "Min (ppm)", "Max (ppm)", "Referans", "Eşleşme", "Yarıçap", "Adet"]

def _ensure_upstream():
    """Extract the unchanged, checksummed upstream release on first launch."""
    archive = ROOT / "upstream-v4.2.0.zip"
    expected = "1108a9dbcb5f5c6c5742f44c0a3243a22dafbdf3dde9c598c76a643fb2774184"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise RuntimeError("Upstream release checksum mismatch.")
    with zipfile.ZipFile(archive) as z:
        destination = ROOT / "upstream"
        for info in z.infolist():
            target = (destination / info.filename).resolve()
            if not target.is_relative_to(destination.resolve()):
                raise RuntimeError("Invalid archive path.")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                data = z.read(info)
                if not target.exists() or target.read_bytes() != data:
                    target.write_bytes(data)

@lru_cache(maxsize=1)
def model():
    _ensure_upstream()
    if rdBase.rdkitVersion != "2026.03.6":
        raise RuntimeError(f"RDKit {rdBase.rdkitVersion} yüklü; veri kodlayıcısı 2026.03.6 gerektiriyor.")
    for name, provenance in [("reference.json.gz", "provenance.json"), ("reference_pooled.json.gz", "provenance_pooled.json")]:
        p = UPSTREAM / "data" / name
        meta = json.loads((p.parent / provenance).read_text())
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != meta["index_sha256"]:
            raise RuntimeError(f"Referans veri dosyası bozuk: {name}")
    spec = spec_from_file_location("nmr_reference_engine", UPSTREAM / "database.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def parse_structure(text, mode="SMILES"):
    if not isinstance(text, str) or not text.strip() or len(text) > 50000:
        raise ValueError("Geçerli ve boş olmayan bir yapı girin.")
    if mode == "SMILES":
        if len(text) > 5000: raise ValueError("SMILES çok uzun.")
        mol = Chem.MolFromSmiles(text.strip())
    else:
        mol = Chem.MolFromMolBlock(text, sanitize=True, removeHs=True)
    if mol is None or not mol.GetNumAtoms():
        raise ValueError("Molekül okunamadı. SMILES ya da çizimdeki valansları kontrol edin.")
    # Match displayed one-based numbering exactly to engine input, with no canonical renumbering.
    for atom in mol.GetAtoms(): atom.SetAtomMapNum(0)
    if not mol.GetNumConformers(): rdDepictor.Compute2DCoords(mol)
    return mol

def run_prediction(text, mode, nucleus, solvent, pooled):
    if nucleus not in ("1H","13C") or solvent not in SOLVENTS:
        raise ValueError("Çekirdek veya çözücü seçimi geçersiz.")
    mol = parse_structure(text, mode)
    result = model().predict(mol, nucleus, solvent=solvent, pooled=bool(pooled), allow_empty=True)
    return mol, result

def table_rows(result):
    # Collapse only identical site estimates, not all chemically equivalent positions.
    groups = {}
    for row in result["data"]:
        key = (row["parent_idx"], row["ppm"], row["method"], row["radius"])
        groups.setdefault(key, []).append(row)
    rows = []
    for (_, _, _, _), g in groups.items():
        r = g[0]
        rows.append([", ".join(str(x["idx"]+1) for x in g), str(r["parent_idx"]+1),
            r["ppm"], r["min"], r["max"], r["references"],
            r["method"], r["radius"], len(g)])
    return sorted(rows, key=lambda r: (-r[2], int(r[1])))

def diagram(mol, highlighted=None):
    # H shifts are assigned to the labelled parent carbon.
    dm = Chem.Mol(mol)
    if not dm.GetNumConformers(): rdDepictor.Compute2DCoords(dm)
    drawer = rdMolDraw2D.MolDraw2DSVG(700, 380)
    options = drawer.drawOptions()
    for atom in dm.GetAtoms():
        atom.SetProp("atomNote", str(atom.GetIdx()+1))
    options.padding = .12
    options.annotationFontScale = .8
    drawer.DrawMolecule(dm, highlightAtoms=list(highlighted or []))
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText().replace("xmlns:svg=", "xmlns:svg=")
    return '<div class="molecule-drawing">'+svg+'</div>'

def spectrum(rows, nucleus, solvent):
    # Stick spectrum: exact shift values, additive assignment count, no J assumptions.
    fig = go.Figure()
    groups = {}
    for row in rows:
        groups.setdefault(row[2], []).append(row)
    for ppm, entries in sorted(groups.items()):
        total = sum(r[8] for r in entries) if nucleus == "1H" else 1
        parents = ", ".join(r[1] for r in entries)
        is_fallback = any(r[6] == "pooled_environment" for r in entries)
        color = "#b45309" if is_fallback else "#0f766e"
        info = f"δ {ppm:.3f} ppm<br>Bağlı atom: {parents}<br>" + ("Çözücü bağımsız tahmin" if is_fallback else f"Çözücü: {solvent}")
        if nucleus == "1H": info += f"<br>Atanan C–H: {total}"
        fig.add_trace(go.Scatter(x=[ppm, ppm],y=[0,total],mode="lines+markers",marker=dict(size=[0,8],color=color),line=dict(color=color,width=2.5),hovertemplate=info+"<extra></extra>",showlegend=False))
    x_range = [12,-1] if nucleus=="1H" else [230,-5]
    if rows: x_range=[max(x_range[0],max(r[2] for r in rows)+1),min(x_range[1],min(r[2] for r in rows)-1)]
    fig.update_layout(template="plotly_white",height=360,margin=dict(l=38,r=20,t=25,b=52),xaxis=dict(title="Kimyasal kayma δ (ppm)",range=x_range),yaxis=dict(title="Atanan H sayısı" if nucleus=="1H" else "Bağıl çubuk",rangemode="tozero", showticklabels=nucleus=="1H"),hovermode="closest",dragmode="zoom",font=dict(family="Arial",color="#18334a"),paper_bgcolor="#ffffff",plot_bgcolor="#ffffff")
    if not rows:
        fig.add_annotation(text="Referans eşleşmesi bulunamadı",showarrow=False,xref="paper",yref="paper",x=.5,y=.5)
    return fig

def export_csv(result, smiles):
    path = Path(tempfile.mkdtemp(prefix="nmrlab_")) / "nmr_prediction.csv"
    cols = ["nucleus","solvent","canonical_smiles","atom_1based","parent_atom_1based","ppm","reference_min","reference_max","reference_molecules","match_method","radius","stereo_matched","status","source","attribution","data_license"]
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w = csv.DictWriter(f,fieldnames=cols); w.writeheader()
        common = dict(nucleus=result["nucleus"],solvent=result["solvent"],canonical_smiles=smiles,source=SOURCE,attribution=ATTRIBUTION,data_license=DATA_LICENSE)
        # One row for every predicted atom; unsupported atom rows are left blank.
        for r in result["data"]:
            w.writerow(dict(common, atom_1based=r["idx"]+1,parent_atom_1based=r["parent_idx"]+1,ppm=r["ppm"],reference_min=r["min"],reference_max=r["max"],reference_molecules=r["references"],match_method=r["method"],radius=r["radius"],stereo_matched=r.get("stereo_matched",""),status="predicted"))
        for i in result["unsupported"]:
            atom = result["mol_with_h"].GetAtomWithIdx(i)
            parent=atom.GetNeighbors()[0].GetIdx() if result["nucleus"]=="1H" and atom.GetDegree() else i
            w.writerow(dict(common, atom_1based=i+1,parent_atom_1based=parent+1,status="unsupported"))
    return str(path)
