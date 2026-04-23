import streamlit as st
import feedparser
import pandas as pd
import email.utils

# Määritetään sivun asetukset
st.set_page_config(
    page_title="Sukututkimus & Historia - Uutiskooste",
    page_icon="📜",
    layout="wide"
)

# Funktio päivämäärän muotoiluun suomalaiseen muotoon
def muotoile_pvm(rss_pvm):
    try:
        parsed_date = email.utils.parsedate_to_datetime(rss_pvm)
        return parsed_date.strftime("%d.%m.%Y %H:%M")
    except:
        return rss_pvm

# Uutisten hakeminen ja välimuistitus (päivittyy kerran tunnissa)
@st.cache_data(ttl=3600)
def hae_uutiset(hakusanat):
    kaikki_uutiset = []
    
    for sana in hakusanat:
        # Hyödynnetään Google Newsin suomenkielistä RSS-syötettä
        url = f"https://news.google.com/rss/search?q={sana}&hl=fi&gl=FI&ceid=FI:fi"
        feed = feedparser.parse(url)
        
        for entry in feed.entries[:15]: # Otetaan maksimissaan 15 tuoreinta per hakusana
            kaikki_uutiset.append({
                "Kategoria": sana.capitalize(),
                "Julkaistu": muotoile_pvm(entry.published),
                "Otsikko": entry.title,
                "Linkki": entry.link,
                # Lisätään piilotettu datetime-arvo järjestämistä varten
                "_sort_date": email.utils.parsedate_to_datetime(entry.published) if hasattr(entry, 'published') else None
            })
            
    return kaikki_uutiset

# Käyttöliittymä
st.title("📜 Sukututkimuksen ja Historian Infotaulu")
st.markdown("Tämä näkymä kerää automaattisesti ajankohtaiset uutiset ja artikkelit verkosta. Tietoja päivitetään tunnin välein.")

st.divider()

# Määritellään kiinnostavat hakusanat 
# Voit vapaasti lisätä tähän termejä, esim. "Kansallisarkisto" tai "paikallishistoria"
hakusanat = ["sukututkimus", "historia", "Kansallisarkisto", "arkeologia"]

with st.spinner('Haetaan uusimpia uutisia...'):
    uutiset = hae_uutiset(hakusanat)

if uutiset:
    # Luodaan DataFrame ja järjestetään se uusimman uutisen mukaan
    df = pd.DataFrame(uutiset)
    df = df.sort_values(by="_sort_date", ascending=False).drop(columns=["_sort_date"])
    
    # Suodatustyökalu sivupalkkiin
    st.sidebar.header("Suodata uutisia")
    valitut_kategoriat = st.sidebar.multiselect(
        "Valitse näytettävät kategoriat:",
        options=df["Kategoria"].unique(),
        default=df["Kategoria"].unique()
    )
    
    suodatettu_df = df[df["Kategoria"].isin(valitut_kategoriat)]
    
    # Näytetään data interaktiivisena taulukkona
    st.dataframe(
        suodatettu_df,
        column_config={
            "Otsikko": st.column_config.TextColumn("Uutisen otsikko", width="large"),
            "Linkki": st.column_config.LinkColumn("Lue koko artikkeli", display_text="Siirry uutiseen 🔗"),
            "Julkaistu": st.column_config.TextColumn("Aika", width="small"),
            "Kategoria": st.column_config.TextColumn("Hakusana", width="small")
        },
        hide_index=True,
        use_container_width=True
    )
    
    st.caption(f"Yhteensä {len(suodatettu_df)} uutista.")
else:
    st.info("Uutisia ei juuri nyt löytynyt. Kokeile myöhemmin uudelleen.")
