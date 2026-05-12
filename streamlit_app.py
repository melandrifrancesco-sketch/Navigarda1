import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from io import StringIO

st.set_page_config(page_title="Gestione Incassi Navi", layout="wide")

st.title("🚢 Sistema Gestione Incassi Navi")

# Funzione per caricare i dati
def load_data():
    try:
        return pd.read_csv('Navi_cleaned.csv')
    except:
        return pd.DataFrame(columns=['Giorno', 'Bigl. A', 'Bigl. B', 'POS', 'Saldo', 'Tot. incasso', 'Check'])

# Sidebar Navigation
with st.sidebar:
    st.title("📋 Menu")
    page = st.radio("Seleziona sezione:", [
        "📝 Inserimento Dati",
        "📊 Dashboard Analisi",
        "📈 Statistiche Dettagliate",
        "⚠️ Alert Anomalie",
        "💰 Rapporti Finanziari",
        "📁 Esporta Dati",
        "📥 Carica Dati da CSV"
    ])
    
    st.divider()
    st.caption("v1.0 - Sistema Gestione Incassi")

df = load_data()

# PAGE 1: INSERIMENTO DATI
if page == "📝 Inserimento Dati":
    st.header("Inserimento Incassi Giornalieri")
    
    with st.form("form_inserimento"):
        st.subheader("Dati di Chiusura")
        
        col1, col2 = st.columns(2)
        with col1:
            giorno = st.number_input("Giorno del mese", min_value=1, max_value=31, value=int(datetime.now().day))
            biglietto_a = st.number_input("Bigl. A (€)", min_value=0.0, step=0.01, format="%.2f")
            biglietto_b = st.number_input("Bigl. B (€)", min_value=0.0, step=0.01, format="%.2f")
        
        with col2:
            pos = st.number_input("Pagamento POS (€)", min_value=0.0, step=0.01, format="%.2f")
            saldo = st.number_input("Saldo Contanti (€)", min_value=0.0, step=0.01, format="%.2f")
            moneta_riporto = st.number_input("Moneta Riporto (€)", min_value=0.0, step=0.01, format="%.2f")

        # Calcoli automatici
        totale_incasso = biglietto_a + biglietto_b
        totale_versato = pos + saldo
        differenza = totale_incasso - totale_versato

        st.divider()
        
        # Anteprima Calcoli
        c1, c2, c3 = st.columns(3)
        c1.metric("Totale Incasso", f"€ {totale_incasso:,.2f}")
        c2.metric("Totale Versato", f"€ {totale_versato:,.2f}")
        c3.metric("Differenza (Check)", f"€ {differenza:,.2f}", delta=-differenza, delta_color="inverse")
        
        submit = st.form_submit_button("REGISTRA CHIUSURA", use_container_width=True)

        if submit:
            nuova_riga = {
                'Giorno': giorno,
                'Bigl. A': biglietto_a,
                'Bigl. B': biglietto_b,
                'POS': pos,
                'Saldo': saldo,
                'Tot. incasso': totale_incasso,
                'Check': differenza
            }
            df = pd.concat([df, pd.DataFrame([nuova_riga])], ignore_index=True)
            df.to_csv('Navi_cleaned.csv', index=False)
            st.success(f"✅ Dati del giorno {giorno} salvati correttamente!")
            st.rerun()

    st.divider()
    st.subheader("📋 Ultime Registrazioni")
    st.dataframe(df.tail(10), use_container_width=True)

# PAGE 2: DASHBOARD ANALISI
elif page == "📊 Dashboard Analisi":
    st.header("Dashboard Analitiche")
    
    if len(df) == 0:
        st.warning("⚠️ Nessun dato disponibile. Inserisci i dati prima.")
    else:
        # KPI Cards
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("📊 Tot. Incasso", f"€ {df['Tot. incasso'].sum():,.2f}")
        col2.metric("📈 Media Giornaliera", f"€ {df['Tot. incasso'].mean():,.2f}")
        col3.metric("🔝 Giorno Migliore", f"€ {df['Tot. incasso'].max():,.2f}")
        col4.metric("🔻 Giorno Peggiore", f"€ {df['Tot. incasso'].min():,.2f}")
        col5.metric("📅 Giorni Registrati", len(df))
        
        st.divider()
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Trend Incasso Giornaliero")
            fig_trend = px.line(df, x='Giorno', y='Tot. incasso', 
                               markers=True, title="Andamento Incasso")
            fig_trend.update_layout(height=400)
            st.plotly_chart(fig_trend, use_container_width=True)
        
        with col2:
            st.subheader("💳 Pagamenti POS vs Contanti")
            payment_data = df[['POS', 'Saldo']].sum()
            fig_pie = px.pie(values=payment_data.values, names=payment_data.index,
                            title="Ripartizione Pagamenti")
            fig_pie.update_layout(height=400)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎫 Biglietti A vs B")
            ticket_data = df[['Bigl. A', 'Bigl. B']].sum()
            fig_bar = px.bar(x=ticket_data.index, y=ticket_data.values,
                            title="Confronto Biglietti", color=ticket_data.index)
            fig_bar.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig_bar, use_container_width=True)
        
        with col2:
            st.subheader("⚠️ Check (Differenze)")
            fig_check = px.bar(df, x='Giorno', y='Check',
                              title="Differenze Giornaliere",
                              color='Check',
                              color_continuous_scale=['red', 'yellow', 'green'])
            fig_check.update_layout(height=400)
            st.plotly_chart(fig_check, use_container_width=True)

# PAGE 3: STATISTICHE DETTAGLIATE
elif page == "📈 Statistiche Dettagliate":
    st.header("Statistiche Dettagliate")
    
    if len(df) == 0:
        st.warning("⚠️ Nessun dato disponibile.")
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            num_giorni = st.slider("Ultimi N giorni", 1, len(df), len(df))
        with col2:
            st.write("")
        
        df_filtered = df.tail(num_giorni)
        
        st.subheader(f"📊 Statistiche (ultimi {num_giorni} giorni)")
        
        stats_data = {
            "Metrica": ["Somma", "Media", "Mediana", "Deviazione Std", "Min", "Max"],
            "Tot. Incasso": [
                f"€ {df_filtered['Tot. incasso'].sum():,.2f}",
                f"€ {df_filtered['Tot. incasso'].mean():,.2f}",
                f"€ {df_filtered['Tot. incasso'].median():,.2f}",
                f"€ {df_filtered['Tot. incasso'].std():,.2f}",
                f"€ {df_filtered['Tot. incasso'].min():,.2f}",
                f"€ {df_filtered['Tot. incasso'].max():,.2f}"
            ],
            "Bigl. A": [
                f"€ {df_filtered['Bigl. A'].sum():,.2f}",
                f"€ {df_filtered['Bigl. A'].mean():,.2f}",
                f"€ {df_filtered['Bigl. A'].median():,.2f}",
                f"€ {df_filtered['Bigl. A'].std():,.2f}",
                f"€ {df_filtered['Bigl. A'].min():,.2f}",
                f"€ {df_filtered['Bigl. A'].max():,.2f}"
            ],
            "Bigl. B": [
                f"€ {df_filtered['Bigl. B'].sum():,.2f}",
                f"€ {df_filtered['Bigl. B'].mean():,.2f}",
                f"€ {df_filtered['Bigl. B'].median():,.2f}",
                f"€ {df_filtered['Bigl. B'].std():,.2f}",
                f"€ {df_filtered['Bigl. B'].min():,.2f}",
                f"€ {df_filtered['Bigl. B'].max():,.2f}"
            ],
            "POS": [
                f"€ {df_filtered['POS'].sum():,.2f}",
                f"€ {df_filtered['POS'].mean():,.2f}",
                f"€ {df_filtered['POS'].median():,.2f}",
                f"€ {df_filtered['POS'].std():,.2f}",
                f"€ {df_filtered['POS'].min():,.2f}",
                f"€ {df_filtered['POS'].max():,.2f}"
            ]
        }
        
        st.dataframe(pd.DataFrame(stats_data), use_container_width=True)
        
        st.divider()
        st.subheader("📋 Dettaglio Giorni")
        st.dataframe(df_filtered, use_container_width=True)

# PAGE 4: ALERT ANOMALIE
elif page == "⚠️ Alert Anomalie":
    st.header("Rilevamento Anomalie")
    
    if len(df) == 0:
        st.warning("⚠️ Nessun dato disponibile.")
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            soglia_differenza = st.number_input("Soglia Differenza (€)", value=50.0, step=10.0)
        with col2:
            std_deviation = st.number_input("Deviazioni Standard", value=2.0, step=0.5)
        
        st.divider()
        
        # Alert 1: Differenze Importanti
        st.subheader("⚠️ Differenze Importanti")
        alert_diff = df[df['Check'].abs() > soglia_differenza]
        if len(alert_diff) > 0:
            st.error(f"🔴 {len(alert_diff)} giorni con differenza > €{soglia_differenza}")
            st.dataframe(alert_diff[['Giorno', 'Tot. incasso', 'POS', 'Saldo', 'Check']], use_container_width=True)
        else:
            st.success(f"✅ Nessuna differenza > €{soglia_differenza}")
        
        st.divider()
        
        # Alert 2: Giorni a Zero
        st.subheader("⚠️ Giorni Senza Incasso")
        alert_zero = df[df['Tot. incasso'] == 0]
        if len(alert_zero) > 0:
            st.error(f"🔴 {len(alert_zero)} giorni con incasso zero")
            st.dataframe(alert_zero, use_container_width=True)
        else:
            st.success("✅ Tutti i giorni hanno incasso > 0")
        
        st.divider()
        
        # Alert 3: Anomalie Statistiche
        st.subheader("⚠️ Anomalie Statistiche")
        mean_incasso = df['Tot. incasso'].mean()
        std_incasso = df['Tot. incasso'].std()
        lower_bound = mean_incasso - (std_deviation * std_incasso)
        upper_bound = mean_incasso + (std_deviation * std_incasso)
        
        anomalie = df[(df['Tot. incasso'] < lower_bound) | (df['Tot. incasso'] > upper_bound)]
        if len(anomalie) > 0:
            st.warning(f"⚠️ {len(anomalie)} giorni anomali (±{std_deviation} std)")
            st.dataframe(anomalie[['Giorno', 'Tot. incasso']], use_container_width=True)
        else:
            st.success(f"✅ Nessuna anomalia rilevata (±{std_deviation} std)")
        
        st.divider()
        
        # Alert 4: Rapporto POS/Contanti
        st.subheader("📊 Analisi Rapporto POS vs Contanti")
        df['Rapporto_POS'] = (df['POS'] / (df['POS'] + df['Saldo'])) * 100
        
        fig_rapporto = px.line(df, x='Giorno', y='Rapporto_POS',
                              title="Percentuale POS nel Tempo",
                              markers=True)
        fig_rapporto.add_hline(y=50, line_dash="dash", line_color="orange", 
                              annotation_text="50% riferimento")
        fig_rapporto.update_layout(height=400)
        st.plotly_chart(fig_rapporto, use_container_width=True)

# PAGE 5: RAPPORTI FINANZIARI
elif page == "💰 Rapporti Finanziari":
    st.header("Rapporti Finanziari")
    
    if len(df) == 0:
        st.warning("⚠️ Nessun dato disponibile.")
    else:
        # Breakdown by categories
        st.subheader("💵 Ripartizione Incassi")
        
        col1, col2, col3 = st.columns(3)
        
        total_bigl_a = df['Bigl. A'].sum()
        total_bigl_b = df['Bigl. B'].sum()
        total_pos = df['POS'].sum()
        total_saldo = df['Saldo'].sum()
        total_incasso = df['Tot. incasso'].sum()
        
        col1.metric("🎫 Biglietti A", f"€ {total_bigl_a:,.2f}")
        col2.metric("🎫 Biglietti B", f"€ {total_bigl_b:,.2f}")
        col3.metric("💳 POS", f"€ {total_pos:,.2f}")
        
        col1, col2, col3 = st.columns(3)
        col1.metric("💵 Contanti", f"€ {total_saldo:,.2f}")
        col2.metric("📊 Tot. Incasso", f"€ {total_incasso:,.2f}")
        
        # Percentages
        st.divider()
        st.subheader("📊 Percentuali")
        
        percentages = {
            "Categoria": ["Bigl. A", "Bigl. B", "POS", "Contanti"],
            "Importo": [f"€ {total_bigl_a:,.2f}", f"€ {total_bigl_b:,.2f}", 
                       f"€ {total_pos:,.2f}", f"€ {total_saldo:,.2f}"],
            "Percentuale": [
                f"{(total_bigl_a/total_incasso*100):.1f}%",
                f"{(total_bigl_b/total_incasso*100):.1f}%",
                f"{(total_pos/(total_pos+total_saldo)*100):.1f}%",
                f"{(total_saldo/(total_pos+total_saldo)*100):.1f}%"
            ]
        }
        
        st.dataframe(pd.DataFrame(percentages), use_container_width=True)
        
        # Pie chart
        col1, col2 = st.columns(2)
        
        with col1:
            fig_pie1 = px.pie(values=[total_bigl_a, total_bigl_b],
                             names=["Bigl. A", "Bigl. B"],
                             title="Ripartizione Biglietti")
            st.plotly_chart(fig_pie1, use_container_width=True)
        
        with col2:
            fig_pie2 = px.pie(values=[total_pos, total_saldo],
                             names=["POS", "Contanti"],
                             title="Ripartizione Pagamenti")
            st.plotly_chart(fig_pie2, use_container_width=True)

# PAGE 6: ESPORTA DATI
elif page == "📁 Esporta Dati":
    st.header("Esportazione Dati")
    
    if len(df) == 0:
        st.warning("⚠️ Nessun dato disponibile per l'esportazione.")
    else:
        st.subheader("📥 Scarica Dati")
        
        col1, col2 = st.columns(2)
        
        # CSV Export
        with col1:
            csv = df.to_csv(index=False)
            st.download_button(
                label="📊 Scarica CSV",
                data=csv,
                file_name="Navi_incassi.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        # Text Report
        with col2:
            report_text = f"""
RAPPORTO INCASSI NAVI
Generato il: {datetime.now().strftime('%d/%m/%Y %H:%M')}

RIEPILOGO GENERALE
==================
Giorni registrati: {len(df)}
Totale incasso: € {df['Tot. incasso'].sum():,.2f}
Media giornaliera: € {df['Tot. incasso'].mean():,.2f}
Incasso massimo: € {df['Tot. incasso'].max():,.2f}
Incasso minimo: € {df['Tot. incasso'].min():,.2f}

DETTAGLI
========
Bigl. A: € {df['Bigl. A'].sum():,.2f}
Bigl. B: € {df['Bigl. B'].sum():,.2f}
POS: € {df['POS'].sum():,.2f}
Contanti: € {df['Saldo'].sum():,.2f}

DIFFERENZE TOTALI
=================
Somma Check: € {df['Check'].sum():,.2f}
"""
            st.download_button(
                label="📄 Scarica Rapporto TXT",
                data=report_text,
                file_name="Rapporto_Incassi.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        st.divider()
        st.subheader("📋 Preview Dati")
        st.dataframe(df, use_container_width=True)

# PAGE 7: CARICA DATI DA CSV
elif page == "📥 Carica Dati da CSV":
    st.header("Caricamento Dati da CSV")
    
    st.subheader("📂 Importa file CSV precedenti")
    st.info("⚠️ Carica un file CSV con i dati storici. Le colonne devono essere: Giorno, Bigl. A, Bigl. B, POS, Saldo, Tot. incasso, Check")
    
    uploaded_file = st.file_uploader("Scegli un file CSV", type="csv")
    
    if uploaded_file is not None:
        try:
            # Read the uploaded CSV
            new_data = pd.read_csv(uploaded_file)
            
            # Validate columns
            required_columns = ['Giorno', 'Bigl. A', 'Bigl. B', 'POS', 'Saldo', 'Tot. incasso', 'Check']
            missing_columns = [col for col in required_columns if col not in new_data.columns]
            
            if missing_columns:
                st.error(f"❌ Colonne mancanti: {', '.join(missing_columns)}")
                st.info(f"Le colonne devono essere: {', '.join(required_columns)}")
            else:
                st.success(f"✅ File caricato correttamente!")
                st.write(f"**Righe trovate:** {len(new_data)}")
                
                st.subheader("👁️ Anteprima Dati")
                st.dataframe(new_data, use_container_width=True)
                
                st.divider()
                
                # Options for loading data
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("✅ Aggiungi ai Dati Esistenti", use_container_width=True):
                        combined_df = pd.concat([df, new_data], ignore_index=True)
                        combined_df = combined_df.drop_duplicates(subset=['Giorno'], keep='first')
                        combined_df.to_csv('Navi_cleaned.csv', index=False)
                        st.success(f"✅ {len(combined_df)} righe salvate! Dati aggiunti ai record esistenti.")
                        st.info(f"Duplicati rimossi: {len(df) + len(new_data) - len(combined_df)}")
                        st.rerun()
                
                with col2:
                    if st.button("🔄 Sostituisci Dati Esistenti", use_container_width=True):
                        new_data.to_csv('Navi_cleaned.csv', index=False)
                        st.success(f"✅ {len(new_data)} righe salvate! Dati precedenti rimossi.")
                        st.rerun()
                
                with col3:
                    if st.button("❌ Annulla", use_container_width=True):
                        st.info("Operazione annullata.")
        
        except pd.errors.ParserError:
            st.error("❌ Errore nel parsing del file CSV. Verifica il formato.")
        except Exception as e:
            st.error(f"❌ Errore: {str(e)}")
    
    st.divider()
    st.subheader("📋 Dati Attuali nel Sistema")
    if len(df) > 0:
        st.write(f"**Totale righe:** {len(df)}")
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Nessun dato caricato nel sistema")
