import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Gestione Incassi Navi", layout="centered")

st.title("🚢 Inserimento Incassi Giornalieri")

# Funzione per caricare i dati (o crearli se il file non esiste)
def load_data():
    try:
        return pd.read_csv('Navi_cleaned.csv')
    except:
        return pd.DataFrame(columns=['Giorno', 'Bigl. A', 'Bigl. B', 'Bigl. C', 'POS', 'Saldo', 'Tot. incasso', 'Check'])

df = load_data()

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
    c2.metric("Differenza (Check)", f"€ {differenza:,.2f}", delta=-differenza, delta_color="inverse")
    
    submit = st.form_submit_button("REGISTRA CHIUSURA")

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
        st.success(f"Dati del giorno {giorno} salvati correttamente!")

st.subheader("Ultime Registrazioni")
st.dataframe(df.tail(5))
