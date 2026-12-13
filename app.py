import streamlit as st
from outils import get_incident 
id_ticket = st.text_input("Numéro du ticket")
if id_ticket:
    ticket = get_incident(id_ticket.strip().upper())
    if "erreur" in ticket:
        st.error(ticket["erreur"])
    else:
        st.write(ticket)