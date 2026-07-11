
import streamlit as st
import requests
import json

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Valsartan Molecule Visualizer",
    page_icon="⚗️",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    body { background-color: #0f0f1a; }
    .main { background-color: #0f0f1a; }
    .stApp { background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 100%); }

    .title-block {
        text-align: center;
        padding: 2rem 1rem 0.5rem;
    }
    .title-block h1 {
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(90deg, #00d4ff, #7b2ff7, #ff6b6b);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .title-block p {
        color: #a0aec0;
        font-size: 1rem;
        margin: 0;
    }
    .credit-tag {
        text-align: center;
        margin-top: 0.3rem;
        font-size: 0.82rem;
        color: #7b2ff7;
        letter-spacing: 0.05em;
    }

    .card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1.2rem;
    }
    .card h3 {
        color: #00d4ff;
        font-size: 1.1rem;
        margin-top: 0;
        margin-bottom: 0.8rem;
    }

    .smiles-box {
        background: #12122a;
        border: 1px solid #7b2ff7;
        border-radius: 10px;
        padding: 0.7rem 1rem;
        font-family: 'Courier New', monospace;
        font-size: 0.78rem;
        color: #e2e8f0;
        word-break: break-all;
        line-height: 1.6;
    }

    .prop-row {
        display: flex;
        justify-content: space-between;
        padding: 0.35rem 0;
        border-bottom: 1px solid rgba(255,255,255,0.06);
        font-size: 0.9rem;
    }
    .prop-label { color: #a0aec0; }
    .prop-val   { color: #e2e8f0; font-weight: 600; }

    .chiral-badge {
        display: inline-block;
        background: linear-gradient(135deg, #7b2ff7, #00d4ff);
        color: white;
        border-radius: 20px;
        padding: 0.25rem 0.85rem;
        font-size: 0.8rem;
        font-weight: 700;
        margin: 0.25rem 0.2rem;
    }

    .stereo-card {
        background: rgba(123,47,247,0.1);
        border: 1px solid rgba(123,47,247,0.3);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin: 0.5rem 0;
    }
    .stereo-card h4 { color: #c084fc; margin: 0 0 0.4rem; font-size: 0.95rem; }
    .stereo-card p  { color: #cbd5e1; font-size: 0.85rem; margin: 0; }

    .viewer-container {
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid rgba(0,212,255,0.3);
    }

    .info-note {
        background: rgba(0,212,255,0.07);
        border-left: 3px solid #00d4ff;
        padding: 0.6rem 1rem;
        border-radius: 0 8px 8px 0;
        color: #94a3b8;
        font-size: 0.82rem;
        margin-top: 0.5rem;
    }
    .section-header {
        font-size: 1.3rem;
        font-weight: 700;
        color: #e2e8f0;
        margin: 1.5rem 0 0.8rem;
        padding-bottom: 0.4rem;
        border-bottom: 2px solid rgba(123,47,247,0.4);
    }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="title-block">
  <h1>⚗️ Valsartan Molecule Visualizer</h1>
  <p>Interactive exploration of structure · SMILES · Chirality · Stereoisomers</p>
</div>
<div class="credit-tag">
  Made by <strong>Hrishav Raj</strong> &nbsp;|&nbsp; Reg No: <strong>RA2511026050015</strong>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ── PubChem fetch helper ──────────────────────────────────────────────────────
COMPOUND_NAME = "Valsartan"
CID = 60846   # PubChem CID for Valsartan

@st.cache_data(show_spinner=False)
def fetch_pubchem_properties():
    props = "MolecularFormula,MolecularWeight,IsomericSMILES,CanonicalSMILES,IUPACName,InChI,InChIKey,XLogP,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,TPSA,HeavyAtomCount"
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{CID}/property/{props}/JSON"
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    return r.json()["PropertyTable"]["Properties"][0]

@st.cache_data(show_spinner=False)
def fetch_sdf():
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{CID}/SDF"
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    return r.text

@st.cache_data(show_spinner=False)
def fetch_png_url():
    return f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{CID}/PNG?image_size=600x400"

@st.cache_data(show_spinner=False)
def fetch_synonyms():
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{CID}/synonyms/JSON"
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    syns = r.json()["InformationList"]["Information"][0]["Synonym"]
    return syns[:12]

# ── Load data ─────────────────────────────────────────────────────────────────
with st.spinner("Fetching Valsartan data from PubChem …"):
    try:
        props    = fetch_pubchem_properties()
        sdf_data = fetch_sdf()
        synonyms = fetch_synonyms()
        data_ok  = True
    except Exception as e:
        st.error(f"Could not reach PubChem: {e}")
        data_ok = False

if not data_ok:
    st.stop()

# ── Layout: two top columns ───────────────────────────────────────────────────
col_left, col_right = st.columns([1.1, 1], gap="large")

# ── LEFT: 2D structure image ──────────────────────────────────────────────────
with col_left:
    st.markdown('<div class="section-header">🔬 2D Structure</div>', unsafe_allow_html=True)
    st.markdown('<div class="viewer-container">', unsafe_allow_html=True)
    st.image(fetch_png_url(), caption="Valsartan – 2D Structure (PubChem)", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">📋 Basic Properties</div>', unsafe_allow_html=True)
    prop_html = f"""
    <div class="card">
      <div class="prop-row"><span class="prop-label">Molecular Formula</span><span class="prop-val">{props.get('MolecularFormula','—')}</span></div>
      <div class="prop-row"><span class="prop-label">Molecular Weight</span><span class="prop-val">{props.get('MolecularWeight','—')} g/mol</span></div>
      <div class="prop-row"><span class="prop-label">XLogP (lipophilicity)</span><span class="prop-val">{props.get('XLogP','—')}</span></div>
      <div class="prop-row"><span class="prop-label">H-Bond Donors</span><span class="prop-val">{props.get('HBondDonorCount','—')}</span></div>
      <div class="prop-row"><span class="prop-label">H-Bond Acceptors</span><span class="prop-val">{props.get('HBondAcceptorCount','—')}</span></div>
      <div class="prop-row"><span class="prop-label">Rotatable Bonds</span><span class="prop-val">{props.get('RotatableBondCount','—')}</span></div>
      <div class="prop-row"><span class="prop-label">Topological Polar Surface Area</span><span class="prop-val">{props.get('TPSA','—')} Å²</span></div>
      <div class="prop-row"><span class="prop-label">Heavy Atom Count</span><span class="prop-val">{props.get('HeavyAtomCount','—')}</span></div>
    </div>
    """
    st.markdown(prop_html, unsafe_allow_html=True)

# ── RIGHT: SMILES + Chirality ─────────────────────────────────────────────────
with col_right:
    st.markdown('<div class="section-header">🧬 SMILES Representations</div>', unsafe_allow_html=True)

    iso_smiles = props.get('IsomericSMILES', '—')
    can_smiles = props.get('CanonicalSMILES', '—')

    st.markdown(f"""
    <div class="card">
      <h3>Isomeric SMILES</h3>
      <div class="smiles-box">{iso_smiles}</div>
      <div class="info-note">
        Encodes stereochemistry using @ (tetrahedral) and / \\ (double-bond) notation.
        The <strong>@</strong> near the chiral carbon of Valsartan indicates <em>S</em> configuration.
      </div>
    </div>
    <div class="card">
      <h3>Canonical SMILES</h3>
      <div class="smiles-box">{can_smiles}</div>
      <div class="info-note">
        Stereochemistry stripped — used for substructure searching and canonical indexing.
      </div>
    </div>
    """, unsafe_allow_html=True)

    # InChI
    inchi    = props.get('InChI', '—')
    inchikey = props.get('InChIKey', '—')
    st.markdown(f"""
    <div class="card">
      <h3>InChI / InChIKey</h3>
      <div class="smiles-box" style="margin-bottom:0.6rem">{inchi}</div>
      <div class="smiles-box" style="background:#0a0a1a; border-color:#00d4ff">{inchikey}</div>
    </div>
    """, unsafe_allow_html=True)

    # IUPAC Name
    iupac = props.get('IUPACName', '—')
    st.markdown(f"""
    <div class="card">
      <h3>IUPAC Name</h3>
      <div class="smiles-box" style="font-family:inherit; font-size:0.85rem">{iupac}</div>
    </div>
    """, unsafe_allow_html=True)

# ── 3D Viewer ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🌐 3D Structure Viewer</div>', unsafe_allow_html=True)

viewer_url = f"https://pubchem.ncbi.nlm.nih.gov/compound/{CID}#section=3D-Conformer"

try:
    import py3Dmol

    view = py3Dmol.view(width="100%", height=480)
    view.addModel(sdf_data, "sdf")
    view.setStyle({"stick": {"radius": 0.15, "colorscheme": "default"},
                   "sphere": {"radius": 0.35, "colorscheme": "default"}})
    view.setBackgroundColor("#0f0f1a")
    view.zoomTo()
    view.spin(True)

    import streamlit.components.v1 as components
    html3d = view._make_html()
    st.markdown('<div class="viewer-container">', unsafe_allow_html=True)
    components.html(html3d, height=490, scrolling=False)
    st.markdown('</div>', unsafe_allow_html=True)
    st.caption("🖱️ Drag to rotate · Scroll to zoom · Right-click to pan")

except ImportError:
    # Fallback: embed PubChem 3D viewer via iframe
    st.markdown(f"""
    <div class="viewer-container">
      <iframe
        src="https://embed.molview.org/v1/?mode=balls&cid={CID}"
        width="100%" height="480"
        style="border:none; border-radius:14px; background:#0f0f1a;"
        title="Valsartan 3D Viewer">
      </iframe>
    </div>
    <p style="color:#94a3b8; font-size:0.8rem; margin-top:0.4rem;">
      3D viewer powered by MolView (requires internet). If blank, 
      <a href="{viewer_url}" target="_blank" style="color:#00d4ff">view on PubChem</a>.
    </p>
    """, unsafe_allow_html=True)

# ── Chiral Centres ────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🔄 Chiral Centres & R/S Configuration</div>', unsafe_allow_html=True)

chiral_col1, chiral_col2 = st.columns(2, gap="large")

with chiral_col1:
    st.markdown("""
    <div class="card">
      <h3>Chiral Atom in Valsartan</h3>
      <p style="color:#cbd5e1; font-size:0.9rem; line-height:1.7;">
        Valsartan has <strong style="color:#c084fc">one chiral centre</strong> — the 
        α-carbon bearing the valeryl amide side chain.
      </p>
      <br>
      <span class="chiral-badge">C* at α-position</span>
      <span class="chiral-badge">S-configuration</span>
      <br><br>
      <div class="prop-row">
        <span class="prop-label">Number of stereocentres</span>
        <span class="prop-val">1</span>
      </div>
      <div class="prop-row">
        <span class="prop-label">Absolute configuration</span>
        <span class="prop-val">(S)</span>
      </div>
      <div class="prop-row">
        <span class="prop-label">CIP designation</span>
        <span class="prop-val">S (sinister)</span>
      </div>
      <div class="prop-row">
        <span class="prop-label">Optical activity</span>
        <span class="prop-val">Levorotatory (−)</span>
      </div>
      <div class="prop-row">
        <span class="prop-label">Biologically active form</span>
        <span class="prop-val">(S)-enantiomer only</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

with chiral_col2:
    st.markdown("""
    <div class="card">
      <h3>How to Assign R/S (CIP Rules)</h3>
      <ol style="color:#cbd5e1; font-size:0.88rem; line-height:1.8; padding-left:1.2rem;">
        <li>Identify the 4 substituents on the chiral carbon.</li>
        <li>Rank them by atomic number (highest → lowest priority).</li>
        <li>Orient the molecule with the <em>lowest-priority</em> group pointing away from you.</li>
        <li>Trace a circle through groups 1→2→3.<br>
            <strong style="color:#00d4ff">Clockwise = R &nbsp;|&nbsp; Counter-clockwise = S</strong>
        </li>
      </ol>
      <div style="background:rgba(0,212,255,0.06); border-radius:10px; padding:0.8rem; margin-top:0.8rem;">
        <p style="color:#94a3b8; font-size:0.83rem; margin:0;">
          In Valsartan the four groups around C* are:<br>
          <span style="color:#c084fc">① –N(tetrazolyl-biphenyl) &gt; ② –CO (amide) &gt; ③ –CH₂CH(CH₃)₂ &gt; ④ –H</span><br>
          → Counter-clockwise → <strong style="color:#7cffb2">S configuration</strong>
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── SMILES annotation visual ──────────────────────────────────────────────────
st.markdown("""
<div class="card">
  <h3>🏷️ Stereodescriptor Notation in SMILES</h3>
  <div style="overflow-x:auto;">
    <table style="width:100%; border-collapse:collapse; font-size:0.86rem;">
      <thead>
        <tr style="background:rgba(123,47,247,0.2);">
          <th style="padding:0.5rem 0.8rem; color:#c084fc; text-align:left;">Symbol</th>
          <th style="padding:0.5rem 0.8rem; color:#c084fc; text-align:left;">Meaning</th>
          <th style="padding:0.5rem 0.8rem; color:#c084fc; text-align:left;">Present in Valsartan?</th>
        </tr>
      </thead>
      <tbody>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06);">
          <td style="padding:0.5rem 0.8rem; color:#00d4ff; font-family:monospace;">@</td>
          <td style="padding:0.5rem 0.8rem; color:#cbd5e1;">Anticlockwise (S) tetrahedral centre</td>
          <td style="padding:0.5rem 0.8rem; color:#7cffb2;">✔ Yes (α-carbon)</td>
        </tr>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06);">
          <td style="padding:0.5rem 0.8rem; color:#00d4ff; font-family:monospace;">@@</td>
          <td style="padding:0.5rem 0.8rem; color:#cbd5e1;">Clockwise (R) tetrahedral centre</td>
          <td style="padding:0.5rem 0.8rem; color:#ff6b6b;">✘ Not present</td>
        </tr>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06);">
          <td style="padding:0.5rem 0.8rem; color:#00d4ff; font-family:monospace;">/ or \\</td>
          <td style="padding:0.5rem 0.8rem; color:#cbd5e1;">Double bond geometry (E/Z)</td>
          <td style="padding:0.5rem 0.8rem; color:#ff6b6b;">✘ Not applicable</td>
        </tr>
      </tbody>
    </table>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Stereoisomers ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🧪 Stereoisomers of Valsartan</div>', unsafe_allow_html=True)

st.markdown("""
<div style="background:rgba(0,212,255,0.05); border:1px solid rgba(0,212,255,0.15);
            border-radius:12px; padding:1rem 1.4rem; margin-bottom:1rem; color:#94a3b8; font-size:0.88rem;">
  Valsartan has <strong style="color:#00d4ff">1 stereocentre</strong>, so there are 
  <strong style="color:#c084fc">2 possible stereoisomers</strong> (2¹ = 2): 
  the <em>(S)</em>-enantiomer (drug) and the <em>(R)</em>-enantiomer (eutomer vs distomer).
</div>
""", unsafe_allow_html=True)

s1, s2, s3 = st.columns(3, gap="medium")

with s1:
    st.markdown(f"""
    <div class="stereo-card">
      <h4>⚕️ (S)-Valsartan — Active Drug</h4>
      <div style="margin:0.4rem 0; font-size:0.78rem; color:#7b2ff7; font-family:monospace; word-break:break-all;">
        {iso_smiles}
      </div>
      <p>The commercially used enantiomer. Marketed as Diovan®. 
         Binds AT₁ receptor with high affinity. Levorotatory.</p>
      <div style="margin-top:0.6rem;">
        <span class="chiral-badge">S-config</span>
        <span class="chiral-badge">Eutomer</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

with s2:
    r_smiles_note = iso_smiles.replace("[C@@H]","[C@H]").replace("[C@H]","[C@@H]") if "@" in iso_smiles else "(R)-enantiomer"
    st.markdown(f"""
    <div class="stereo-card">
      <h4>🔬 (R)-Valsartan — Mirror Image</h4>
      <div style="margin:0.4rem 0; font-size:0.78rem; color:#7b2ff7; font-family:monospace; word-break:break-all;">
        {r_smiles_note}
      </div>
      <p>Non-therapeutic enantiomer (distomer). Identical physical properties except 
         optical rotation. Not used clinically.</p>
      <div style="margin-top:0.6rem;">
        <span class="chiral-badge">R-config</span>
        <span class="chiral-badge">Distomer</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

with s3:
    st.markdown(f"""
    <div class="stereo-card">
      <h4>⚖️ (±)-Valsartan — Racemate</h4>
      <div style="margin:0.4rem 0; font-size:0.78rem; color:#7b2ff7; font-family:monospace; word-break:break-all;">
        50 % (S) + 50 % (R) mixture
      </div>
      <p>Equal mix of both enantiomers. No net optical rotation. 
         Half the potency of pure (S)-form. Not marketed.</p>
      <div style="margin-top:0.6rem;">
        <span class="chiral-badge">Racemic</span>
        <span class="chiral-badge">Optically inactive</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── Comparison table ──────────────────────────────────────────────────────────
st.markdown("""
<div class="card" style="margin-top:1rem;">
  <h3>📊 Enantiomer Comparison Table</h3>
  <div style="overflow-x:auto;">
    <table style="width:100%; border-collapse:collapse; font-size:0.87rem;">
      <thead>
        <tr style="background:rgba(123,47,247,0.2);">
          <th style="padding:0.55rem 0.9rem; color:#c084fc; text-align:left;">Property</th>
          <th style="padding:0.55rem 0.9rem; color:#7cffb2; text-align:center;">(S)-Valsartan</th>
          <th style="padding:0.55rem 0.9rem; color:#ff6b6b; text-align:center;">(R)-Valsartan</th>
        </tr>
      </thead>
      <tbody>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06);">
          <td style="padding:0.5rem 0.9rem; color:#a0aec0;">Molecular Formula</td>
          <td style="padding:0.5rem 0.9rem; color:#e2e8f0; text-align:center;">C₂₄H₂₉N₅O₃</td>
          <td style="padding:0.5rem 0.9rem; color:#e2e8f0; text-align:center;">C₂₄H₂₉N₅O₃</td>
        </tr>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06); background:rgba(255,255,255,0.02);">
          <td style="padding:0.5rem 0.9rem; color:#a0aec0;">Molecular Weight</td>
          <td style="padding:0.5rem 0.9rem; color:#e2e8f0; text-align:center;">435.52 g/mol</td>
          <td style="padding:0.5rem 0.9rem; color:#e2e8f0; text-align:center;">435.52 g/mol</td>
        </tr>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06);">
          <td style="padding:0.5rem 0.9rem; color:#a0aec0;">Optical Rotation</td>
          <td style="padding:0.5rem 0.9rem; color:#7cffb2; text-align:center;">−</td>
          <td style="padding:0.5rem 0.9rem; color:#ff6b6b; text-align:center;">+</td>
        </tr>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06); background:rgba(255,255,255,0.02);">
          <td style="padding:0.5rem 0.9rem; color:#a0aec0;">AT₁ Binding Affinity</td>
          <td style="padding:0.5rem 0.9rem; color:#7cffb2; text-align:center;">High (eutomer)</td>
          <td style="padding:0.5rem 0.9rem; color:#ff6b6b; text-align:center;">Low (distomer)</td>
        </tr>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06);">
          <td style="padding:0.5rem 0.9rem; color:#a0aec0;">Clinical Use</td>
          <td style="padding:0.5rem 0.9rem; color:#7cffb2; text-align:center;">✔ Yes (Diovan®)</td>
          <td style="padding:0.5rem 0.9rem; color:#ff6b6b; text-align:center;">✘ No</td>
        </tr>
        <tr style="border-bottom:1px solid rgba(255,255,255,0.06); background:rgba(255,255,255,0.02);">
          <td style="padding:0.5rem 0.9rem; color:#a0aec0;">Melting Point</td>
          <td style="padding:0.5rem 0.9rem; color:#e2e8f0; text-align:center;">Same</td>
          <td style="padding:0.5rem 0.9rem; color:#e2e8f0; text-align:center;">Same</td>
        </tr>
        <tr>
          <td style="padding:0.5rem 0.9rem; color:#a0aec0;">Solubility</td>
          <td style="padding:0.5rem 0.9rem; color:#e2e8f0; text-align:center;">Same</td>
          <td style="padding:0.5rem 0.9rem; color:#e2e8f0; text-align:center;">Same</td>
        </tr>
      </tbody>
    </table>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Synonyms ──────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🏷️ Common Synonyms & Trade Names</div>', unsafe_allow_html=True)
badges = "".join([f'<span class="chiral-badge">{s}</span>' for s in synonyms])
st.markdown(f'<div class="card"><div>{badges}</div></div>', unsafe_allow_html=True)

# ── Pharmacology ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">💊 Pharmacological Overview</div>', unsafe_allow_html=True)
st.markdown("""
<div class="card">
  <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem;">
    <div>
      <div class="prop-row"><span class="prop-label">Drug Class</span><span class="prop-val">ARB (Angiotensin II Receptor Blocker)</span></div>
      <div class="prop-row"><span class="prop-label">Target Receptor</span><span class="prop-val">AT₁ (Angiotensin II type 1)</span></div>
      <div class="prop-row"><span class="prop-label">Mechanism</span><span class="prop-val">Competitive antagonist</span></div>
      <div class="prop-row"><span class="prop-label">Brand Name</span><span class="prop-val">Diovan® (Novartis)</span></div>
    </div>
    <div>
      <div class="prop-row"><span class="prop-label">Indications</span><span class="prop-val">Hypertension, Heart failure, Post-MI</span></div>
      <div class="prop-row"><span class="prop-label">Bioavailability</span><span class="prop-val">~25%</span></div>
      <div class="prop-row"><span class="prop-label">Protein Binding</span><span class="prop-val">~95%</span></div>
      <div class="prop-row"><span class="prop-label">Half-life</span><span class="prop-val">~6 hours</span></div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center; padding:1rem; color:#475569; font-size:0.8rem;">
  Data sourced from <strong>PubChem</strong> (NIH) · Visualization by <strong>py3Dmol / MolView</strong><br>
  <span style="color:#7b2ff7">Made by <strong>Hrishav Raj</strong> | Reg No: <strong>RA2511026050015</strong></span>
</div>
""", unsafe_allow_html=True)
