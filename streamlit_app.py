import streamlit as st
import io
from datetime import datetime

# --- CONFIGURAZIONE PAGINA ---
st.set_page_config(
    page_title="DPIA Intelligente - AVIS Provinciale Pavia",
    page_icon="🩸",
    layout="wide"
)

# --- GESTIONE PDF ---
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# --- DIZIONARI DATI ---
def get_correlazioni():
    return {
        "finalita_correlazioni": {
            "gestione_rapporto_associativo": {"desc": "Gestione del rapporto associativo con i donatori AVIS per finalità statutarie"},
            "promozione_donazioni": {"desc": "Attività di promozione e sensibilizzazione per incrementare le donazioni"},
            "attivita_sociali": {"desc": "Organizzazione eventi sociali, riconoscimenti e benemerenze"},
            "gestione_volontari": {"desc": "Gestione volontari e attività formative interne"},
            "programmazione_raccolta_asst": {
                "desc": "Programmazione coordinata della raccolta sangue con le ASST del territorio",
                "warning": "⚠️ CONTITOLARITÀ OBBLIGATORIA: Richiede accordo scritto ex art. 26 GDPR con limitazioni specifiche per ASST"
            },
            "gestione_udr_associative": {
                "desc": "Gestione operativa delle Unità di Raccolta associative",
                "warning": "⚠️ CONTITOLARITÀ: AVIS mantiene controllo primario su anagrafica e contatti donatori"
            },
            "chiamata_donatori": {"desc": "Chiamata e convocazione donatori per le donazioni programmate"}
        },
        "base_giuridica_descrizioni": {
            "consenso": "Consenso esplicito dell'interessato (art. 6, par. 1, lett. a GDPR)",
            "contratto": "Esecuzione di un contratto (art. 6, par. 1, lett. b GDPR)",
            "obbligo_legge": "Adempimento di un obbligo legale (art. 6, par. 1, lett. c GDPR)",
            "interesse_vitale": "Salvaguardia interessi vitali (art. 6, par. 1, lett. d GDPR)",
            "interesse_pubblico": "Esecuzione compito interesse pubblico (art. 6, par. 1, lett. e GDPR)",
            "interesse_legittimo": "Legittimo interesse del titolare (art. 6, par. 1, lett. f GDPR)",
            "art_9_2_d_associazioni": "Attività legittime associazioni no-profit (art. 9, par. 2, lett. d)",
            "art_2_sexies_o": "Rapporti pubblico/Terzo Settore (Codice Privacy)",
            "art_2_sexies_t_trasfusioni": "Attività correlate alle trasfusioni (Codice Privacy)",
            "art_2_sexies_u_trasfusioni": "Attività sistema trasfusionale nazionale (Codice Privacy)"
        },
        "categorie_interessati": {
            "donatori_soci": "Donatori AVIS (soci)",
            "aspiranti_donatori": "Aspiranti donatori",
            "volontari": "Volontari dell'associazione",
            "dipendenti": "Dipendenti/collaboratori",
            "familiari": "Familiari dei donatori",
            "terzi": "Altri soggetti terzi"
        },
        "categorie_dati": {
            "anagrafici": "Dati anagrafici (Nome, CF, indirizzo)",
            "contatti": "Recapiti (Telefono, Email)",
            "sanitari": "Dati sanitari (Gruppo sanguigno, esami, idoneità)",
            "storico": "Storico donazioni e benemerenze",
            "biometrici": "Dati biometrici/Foto",
            "bancari": "Dati bancari (IBAN per rimborsi/pagamenti)"
        },
        "modalita_raccolta": {
            "diretto": "Direttamente dall'interessato",
            "asst": "Da ASST/Strutture sanitarie",
            "terzi": "Da terzi autorizzati / Altre AVIS",
            "web": "Da sito web / App / Social"
        },
        "sistemi": {
            "gestionale": "Gestionale AVIS (Associativo)",
            "sistemi_asst": "Sistemi informatici ASST (Emonet, ecc.)",
            "cloud": "Servizi Cloud (Drive, Posta, Backup)",
            "cartaceo": "Archivio cartaceo",
            "locali": "PC/Server locali"
        },
        "rischi": {
            "accesso_non_autorizzato": "Accesso non autorizzato ai dati",
            "perdita_dati": "Perdita/distruzione accidentale dati",
            "uso_improprio_asst": "Uso improprio dati da parte ASST",
            "data_breach": "Violazione di sicurezza (Data Breach)",
            "violazione_minimizzazione": "Raccolta dati eccedenti",
            "profilazione": "Profilazione non autorizzata"
        },
        "misure": {
            "tecniche": ["Controllo accessi (Password/MFA)", "Crittografia dati", "Backup sicuri e testati", "Pseudonimizzazione"],
            "organizzative": ["Formazione personale", "Informativa completa", "Procedure Data Breach", "Nomina responsabili esterni"],
            "specifiche_avis": ["Accordo contitolarità art. 26 GDPR", "Divieto contatti diretti per ASST", "Controllo primario AVIS sui dati"]
        }
    }

def calcola_livello_rischio(finalita, rischi, sistemi):
    score = 0
    # Pesi Finalità
    if "programmazione_raccolta_asst" in finalita: score += 4
    if "gestione_udr_associative" in finalita: score += 4
    if "chiamata_donatori" in finalita: score += 2
    
    # Pesi Rischi
    score += len(rischi) * 1.5
    
    # Pesi Sistemi
    if "sistemi_asst" in sistemi: score += 3
    if "cloud" in sistemi: score += 2
    
    if score <= 5: return "BASSO", "#28a745", "Rischio minimo gestibile con misure base."
    elif score <= 10: return "MEDIO", "#ffc107", "Rischio moderato, richiede monitoraggio periodico."
    elif score <= 15: return "ALTO", "#fd7e14", "Rischio significativo: Misure rafforzate necessarie."
    else: return "MOLTO ALTO", "#dc3545", "⚠️ CONSULTAZIONE PREVENTIVA GARANTE OBBLIGATORIA"

# --- INTERFACCIA WEB ---
def main():
    st.title("🩸 DPIA Intelligente - AVIS Provinciale Pavia")
    st.markdown("Generatore completo conforme al GDPR e Linee Guida AVIS.")

    # Sidebar: Info Generali
    with st.sidebar:
        st.header("📋 Info Generali")
        denominazione = st.text_input("Denominazione Trattamento", "Gestione Donatori e Attività Associativa")
        responsabile = st.text_input("Responsabile Valutazione", "Il Presidente")
        data_doc = st.date_input("Data Redazione", datetime.now())
        versione = st.text_input("Versione", "1.0")
        
        st.divider()
        st.subheader("DPO & Privacy Team")
        has_dpo = st.checkbox("DPO Designato")
        dpo_nome = st.text_input("Nome DPO", disabled=not has_dpo)
        dpo_email = st.text_input("Email DPO", disabled=not has_dpo)
        
        st.divider()
        st.subheader("Conservazione")
        conservazione = st.text_area("Periodo Conservazione", "Dati donatori: illimitato per tracciabilità trasfusionale (art. 66 L. 219/2005).")

    # Recupera i dati
    db = get_correlazioni()
    
    # Tabs
    tabs = st.tabs(["1. Finalità & Basi", "2. Dati & Soggetti", "3. Sistemi & Modalità", "4. Rischi & Misure", "5. Export Documento"])

    # Variabili di stato per raccogliere i dati
    sel_finalita = []
    sel_base6 = []
    sel_base9 = []
    sel_interessati = []
    sel_dati = []
    sel_sistemi = []
    sel_modalita = []
    sel_rischi = []
    sel_misure = []
    
    # --- TAB 1: FINALITÀ E BASI ---
    with tabs[0]:
        st.subheader("Finalità del Trattamento")
        for key, val in db["finalita_correlazioni"].items():
            col1, col2 = st.columns([0.1, 0.9])
            if col1.checkbox("", key=f"fin_{key}"):
                sel_finalita.append(key)
            col2.markdown(f"**{key.replace('_', ' ').title()}**")
            col2.caption(val["desc"])
            if "warning" in val:
                col2.warning(val["warning"])
        
        st.divider()
        col_b6, col_b9 = st.columns(2)
        with col_b6:
            st.subheader("Base Giuridica Art. 6 GDPR")
            for k, v in db["base_giuridica_descrizioni"].items():
                if "art_9" not in k and "art_2" not in k:
                    if st.checkbox(v, key=f"b6_{k}"): sel_base6.append(v)
        
        with col_b9:
            st.subheader("Dati Particolari Art. 9 GDPR")
            for k, v in db["base_giuridica_descrizioni"].items():
                if "art_9" in k or "art_2" in k:
                    if st.checkbox(v, key=f"b9_{k}"): sel_base9.append(v)

    # --- TAB 2: DATI E SOGGETTI ---
    with tabs[1]:
        col_int, col_cat = st.columns(2)
        with col_int:
            st.subheader("Categorie Interessati")
            for k, v in db["categorie_interessati"].items():
                # Aggiunto prefisso "int_" per evitare conflitti
                if st.checkbox(v, key=f"int_{k}"): sel_interessati.append(v)
        
        with col_cat:
            st.subheader("Categorie di Dati")
            for k, v in db["categorie_dati"].items():
                # Aggiunto prefisso "dat_" per evitare conflitti
                if st.checkbox(v, key=f"dat_{k}"): sel_dati.append(v)

    # --- TAB 3: SISTEMI ---
    with tabs[2]:
        col_sys, col_mod = st.columns(2)
        with col_sys:
            st.subheader("Sistemi Utilizzati")
            for k, v in db["sistemi"].items():
                if st.checkbox(v, key=f"sys_{k}"): sel_sistemi.append(k)
            
            # Logica Cloud
            cloud_details = ""
            if "cloud" in sel_sistemi:
                st.info("☁️ Dettagli Cloud Provider richiesti")
                cp = st.text_input("Nome Provider Cloud (es. Google, Aruba)")
                cl = st.text_input("Localizzazione Server (es. UE/Irlanda)")
                cloud_details = f"Provider: {cp} - Loc: {cl}"

        with col_mod:
            st.subheader("Modalità di Raccolta")
            for k, v in db["modalita_raccolta"].items():
                # Aggiunto prefisso "mod_" per evitare conflitti con la chiave "terzi"
                if st.checkbox(v, key=f"mod_{k}"): sel_modalita.append(v)

    # --- TAB 4: RISCHI E MISURE ---
    with tabs[3]:
        st.subheader("Analisi dei Rischi")
        for k, v in db["rischi"].items():
            if st.checkbox(v, key=f"risk_{k}"): sel_rischi.append(k)
            
        st.divider()
        st.subheader("Misure di Sicurezza Implementate")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**Misure Tecniche**")
            for m in db["misure"]["tecniche"]:
                if st.checkbox(m, key=f"mis_tec_{m}"): sel_misure.append(m)
        with c2:
            st.markdown("**Misure Organizzative**")
            for m in db["misure"]["organizzative"]:
                if st.checkbox(m, key=f"mis_org_{m}"): sel_misure.append(m)
        with c3:
            st.markdown("**Specifiche AVIS/ASST**")
            for m in db["misure"]["specifiche_avis"]:
                if st.checkbox(m, key=f"mis_avis_{m}"): sel_misure.append(m)

    # --- TAB 5: EXPORT ---
    with tabs[4]:
        st.header("Valutazione Finale")
        
        livello, colore, msg = calcola_livello_rischio(sel_finalita, sel_rischi, sel_sistemi)
        
        st.markdown(f"""
        <div style="padding: 20px; background-color: {colore}; color: white; border-radius: 10px; text-align: center; margin-bottom: 20px;">
            <h2 style="margin:0;">LIVELLO DI RISCHIO: {livello}</h2>
            <p style="font-size: 1.2em;">{msg}</p>
        </div>
        """, unsafe_allow_html=True)

        if livello in ["ALTO", "MOLTO ALTO"]:
            st.error("⚠️ ATTENZIONE: Il rischio residuo è elevato. Necessaria consultazione DPO e possibile consultazione Garante.")

        # Preparazione Dati per Export
        st.subheader("Esportazione")
        
        # HTML GENERATOR
        html_out = f"""
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; }}
                h1 {{ color: #b71c1c; border-bottom: 2px solid #b71c1c; }}
                h2 {{ color: #555; background: #eee; padding: 5px; margin-top: 20px; }}
                .risk-box {{ padding: 15px; background: {colore}; color: white; font-weight: bold; text-align: center; }}
                .warning {{ color: #d32f2f; font-weight: bold; }}
            </style>
        </head>
        <body>
            <h1>DPIA - {denominazione}</h1>
            <p><strong>Ente:</strong> AVIS Provinciale Pavia<br>
            <strong>Responsabile:</strong> {responsabile}<br>
            <strong>Data:</strong> {data_doc}</p>
            
            <div class='risk-box'>LIVELLO RISCHIO CALCOLATO: {livello}</div>
            <p>{msg}</p>

            <h2>1. Finalità del Trattamento</h2>
            <ul>{''.join([f'<li>{f.replace("_", " ").title()}</li>' for f in sel_finalita])}</ul>

            <h2>2. Basi Giuridiche</h2>
            <p><strong>Art. 6:</strong> {", ".join(sel_base6)}</p>
            <p><strong>Art. 9:</strong> {", ".join(sel_base9)}</p>

            <h2>3. Dati e Interessati</h2>
            <p><strong>Interessati:</strong> {", ".join(sel_interessati)}</p>
            <p><strong>Categorie Dati:</strong> {", ".join(sel_dati)}</p>

            <h2>4. Sistemi e Misure</h2>
            <p><strong>Sistemi:</strong> {", ".join([s.replace("_", " ").title() for s in sel_sistemi])} {cloud_details}</p>
            <p><strong>Misure Adottate:</strong></p>
            <ul>{''.join([f'<li>{m}</li>' for m in sel_misure])}</ul>

            <h2>5. Disclaimer</h2>
            <p><em>Documento generato automaticamente. Richiede validazione legale.</em></p>
        </body>
        </html>
        """

        col_d1, col_d2 = st.columns(2)
        col_d1.download_button("📄 Scarica Report HTML", html_out, "DPIA_AVIS.html", "text/html")

        # PDF GENERATOR
        if PDF_AVAILABLE:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
            story = []
            styles = getSampleStyleSheet()
            style_title = styles['Title']
            style_h2 = styles['Heading2']
            style_normal = styles['Normal']

            # Intestazione
            story.append(Paragraph("VALUTAZIONE D'IMPATTO (DPIA)", style_title))
            story.append(Paragraph("AVIS PROVINCIALE PAVIA", style_h2))
            story.append(Spacer(1, 1*cm))

            # Info
            data_list = [
                ["Trattamento:", denominazione],
                ["Responsabile:", responsabile],
                ["Data:", str(data_doc)],
                ["Versione:", versione]
            ]
            if has_dpo:
                data_list.append(["DPO:", f"{dpo_nome} ({dpo_email})"])
            
            t = Table(data_list, colWidths=[4*cm, 10*cm])
            t.setStyle(TableStyle([('FONT', (0,0), (0,-1), 'Helvetica-Bold'), ('GRID', (0,0), (-1,-1), 0.5, colors.grey)]))
            story.append(t)
            story.append(Spacer(1, 1*cm))

            # Sezioni
            sections = [
                ("Finalità", [f.replace("_", " ").title() for f in sel_finalita]),
                ("Basi Giuridiche (Art. 6)", sel_base6),
                ("Dati Particolari (Art. 9)", sel_base9),
                ("Interessati", sel_interessati),
                ("Categorie Dati", sel_dati),
                ("Sistemi", [s.replace("_", " ").title() for s in sel_sistemi]),
                ("Misure di Sicurezza", sel_misure)
            ]

            for title, items in sections:
                story.append(Paragraph(title, style_h2))
                if items:
                    for item in items:
                        story.append(Paragraph(f"• {item}", style_normal))
                else:
                    story.append(Paragraph("Nessuna selezione", style_normal))
                story.append(Spacer(1, 0.5*cm))

            # Rischio Finale
            story.append(Spacer(1, 1*cm))
            risk_style = ParagraphStyle('Risk', parent=style_normal, backColor=colors.HexColor(colore), textColor=colors.white, borderPadding=10, alignment=1)
            story.append(Paragraph(f"RISCHIO CALCOLATO: {livello}", risk_style))
            story.append(Spacer(1, 0.5*cm))
            story.append(Paragraph(msg, style_normal))

            doc.build(story)
            buffer.seek(0)
            col_d2.download_button("📋 Scarica Report PDF", buffer, "DPIA_AVIS.pdf", "application/pdf")

if __name__ == "__main__":
    main()