
import streamlit as st
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
import io
import zipfile
from datetime import datetime

st.set_page_config(page_title="Easy CTN — Générateur de factures", layout="centered")

st.title("🧾 Générateur de factures — Easy CTN")
st.caption("Génère une facture par transaction à partir de votre fichier Excel (comme *test_facture.xlsx*).")

with st.expander("⚙️ Paramètres de génération"):
    colA, colB = st.columns(2)
    invoice_prefix = colA.text_input("Préfixe facture", value="Sh-")
    start_number = colB.number_input("Numéro de départ", min_value=1, value=61, step=1)
    currency = colA.selectbox("Devise", options=["€", "$CAD"], index=0)
    processing_fee = colB.number_input("Processing fees (montant unitaire)", min_value=0.0, value=40.0, step=5.0)
    sender_name = st.text_input("Émetteur (From)", value="Easyctn Oü")
    sender_block = st.text_area("Coordonnées émetteur", value="Tornimäe Tn 3 // 5 // 7\n10145 Kesklinna Linnaosa, Tallinn, Harju Maakond\nEstonia\nVAT No.: EE102825824\nIBAN: NL03FNOM0905721193\nBIC/SWIFT: FNOMNL22XXX")
    show_reference_on_item = st.checkbox("Afficher le numéro ECTN à côté de 'ECTN COST'", value=True)

uploaded = st.file_uploader("📥 Déposez votre fichier Excel (ex. test_facture.xlsx)", type=["xlsx"])

def draw_invoice(pdf, row, number, params):
    width, height = A4
    # Header bar
    pdf.setFillColor(colors.HexColor("#003366"))
    pdf.rect(0, height - 60, width, 60, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(20, height - 38, "INVOICE")
    # Meta
    issue_date = pd.to_datetime(row.get("Date", pd.Timestamp.today())).strftime("%d.%m.%Y")
    inv_no = f'{params["prefix"]}{number:05d}'
    # Sender block
    pdf.setFillColor(colors.black)
    pdf.setFont("Helvetica", 10)
    pdf.drawString(20, height - 85, params["sender_name"])
    y = height - 100
    for line in params["sender_block"].splitlines():
        pdf.drawString(20, y, line)
        y -= 12
    # Recipient
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(350, height - 85, "Bill To:")
    pdf.setFont("Helvetica", 10)
    recip_lines = [str(row.get("Supplier","")).strip() or "—"]
    y2 = height - 100
    for line in recip_lines:
        pdf.drawString(350, y2, line)
        y2 -= 12
    # Invoice meta box
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(350, height - 150, f"Invoice No.: {inv_no}")
    pdf.setFont("Helvetica", 10)
    pdf.drawString(350, height - 165, f"Issue date: {issue_date}")
    pdf.drawString(350, height - 180, f"Currency: {params['currency']}")
    # Table header
    top = height - 220
    pdf.setFillColor(colors.HexColor("#003366"))
    pdf.rect(20, top, width - 40, 20, fill=1)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(30, top + 5, "Item")
    pdf.drawString(300, top + 5, "Qty")
    pdf.drawString(360, top + 5, "Unit")
    pdf.drawString(430, top + 5, "Unit price")
    pdf.drawString(520, top + 5, "Amount")
    # Items
    y = top - 20
    pdf.setFillColor(colors.black)
    pdf.setFont("Helvetica", 10)
    # Row 1: Processing fees
    pdf.rect(20, y, width - 40, 20, fill=0)
    pdf.drawString(30, y + 5, "Processing fees")
    pdf.drawString(310, y + 5, "1")
    pdf.drawString(370, y + 5, "piece")
    pdf.drawRightString(510, y + 5, f"{params['processing_fee']:.2f} {params['currency']}")
    pdf.drawRightString(590, y + 5, f"{params['processing_fee']:.2f} {params['currency']}")
    # Row 2: ECTN COST
    y -= 20
    ectn_value = float(row.get("Value of ECTN", 0) or 0)
    ectn_label = "ECTN COST"
    if params["show_ref"]:
        ref = str(row.get("ECTN Number","") or row.get("Draft ECTN",""))
        if ref:
            ectn_label += f" {ref}"
    pdf.rect(20, y, width - 40, 20, fill=0)
    pdf.drawString(30, y + 5, ectn_label)
    pdf.drawString(310, y + 5, "1")
    pdf.drawString(370, y + 5, "piece")
    pdf.drawRightString(510, y + 5, f"{ectn_value:.2f} {params['currency']}")
    pdf.drawRightString(590, y + 5, f"{(params['processing_fee']+ectn_value):.2f} {params['currency']}")  # temp write total here, fixed below
    # Fix: amounts per line
    pdf.drawRightString(590, y + 5, f"{ectn_value:.2f} {params['currency']}")
    # Total
    total = params["processing_fee"] + ectn_value
    y -= 30
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(30, y + 5, "Total (excl. VAT)")
    pdf.drawRightString(590, y + 5, f"{total:.2f} {params['currency']}")
    # Footer
    y -= 40
    pdf.setFont("Helvetica", 8)
    pdf.drawString(20, y, "Regularization")
    # Optional references
    y -= 12
    ref_text = f"Reference: {str(row.get('Référence BL','')).strip()} | Draft: {str(row.get('Draft ECTN','')).strip()} | State: {str(row.get('State','')).strip()}"
    pdf.drawString(20, y, ref_text[:1000])

def make_zip(df, params):
    mem_zip = io.BytesIO()
    with zipfile.ZipFile(mem_zip, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        counter = params["start_number"]
        for idx, row in df.iterrows():
            buffer = io.BytesIO()
            c = canvas.Canvas(buffer, pagesize=A4)
            draw_invoice(c, row, counter, params)
            c.showPage(); c.save()
            inv_filename = f"{params['prefix']}{counter:05d}.pdf"
            zf.writestr(inv_filename, buffer.getvalue())
            counter += 1
    mem_zip.seek(0)
    return mem_zip

if uploaded is not None:
    try:
        df = pd.read_excel(uploaded)
        st.success(f"Fichier chargé : {uploaded.name} — {len(df)} lignes")
        st.dataframe(df.head(20))
        if st.button("🚀 Générer les factures (ZIP)"):
            params = dict(prefix=invoice_prefix, start_number=int(start_number), currency=currency,
                          processing_fee=float(processing_fee), sender_name=sender_name,
                          sender_block=sender_block, show_ref=show_reference_on_item)
            zip_bytes = make_zip(df, params)
            st.download_button("💾 Télécharger les PDF (ZIP)", data=zip_bytes, file_name="factures_easyctn.zip", mime="application/zip")
    except Exception as e:
        st.error(f"Erreur de lecture du fichier : {e}")
