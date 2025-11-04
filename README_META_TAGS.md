# Meta Tags Optimizer 🔍

Een krachtige tool om meta-descriptions en meta-titels automatisch te optimaliseren naar de juiste lengte voor Google, met behulp van Claude AI.

## Functies ✨

- **Intelligente Optimalisatie**: Gebruikt Claude AI om meta-tags te herschrijven naar de optimale lengte
- **Automatische Retry Logica**: Blijft proberen tot de juiste lengte is bereikt (configureerbaar)
- **Batch Processing**: Verwerk meerdere meta-tags tegelijk via CSV upload
- **Lengte Validatie**: Controleert of titels en beschrijvingen voldoen aan Google's aanbevelingen
- **Behoud van Kernboodschap**: Het product blijft zichtbaar, zelfs bij inkorting
- **Streamlit Interface**: Gebruiksvriendelijke web interface
- **Download Resultaten**: Exporteer geoptimaliseerde data naar CSV

## Google's Aanbevelingen 📏

- **Meta Titel**: 50-60 karakters
- **Meta Beschrijving**: 150-160 karakters

Deze lengtes zijn instelbaar in de applicatie.

## Installatie 🚀

### 1. Clone de repository
```bash
git clone <repository-url>
cd Embedding
```

### 2. Installeer dependencies
```bash
pip install -r requirements.txt
```

### 3. Verkrijg een Claude API Key
- Ga naar [Anthropic Console](https://console.anthropic.com/)
- Maak een account aan of log in
- Genereer een nieuwe API key
- Bewaar deze veilig

## Gebruik 💡

### 1. Start de applicatie
```bash
streamlit run meta_tags_optimizer.py
```

Dit opent automatisch je browser op `http://localhost:8501`

### 2. Configureer de tool

In de **sidebar** kun je instellen:

- **Claude API Key**: Voer je Anthropic API key in
- **Aangepaste Prompt**: Pas de instructies voor Claude aan
- **Lengte Instellingen**: Stel min/max lengtes in voor titels en beschrijvingen
- **Max Pogingen**: Hoeveel keer moet Claude proberen de juiste lengte te bereiken?

### 3. Bereid je CSV voor

Je CSV bestand moet minimaal één van deze kolommen bevatten:
- `title` - De meta-titel die geoptimaliseerd moet worden
- `description` - De meta-beschrijving die geoptimaliseerd moet worden

Optionele kolommen:
- `url` - De URL van de pagina
- `product` - De productnaam of andere identifier

**Voorbeeld CSV structuur:**
```csv
url,product,title,description
https://example.com/product1,Laptop Premium,"Lange titel die te veel karakters bevat","Lange beschrijving..."
https://example.com/product2,Smartphone,"Korte titel","Korte beschrijving"
```

### 4. Upload en verwerk

1. Upload je CSV bestand via de file uploader
2. Bekijk de data preview om te controleren of alles goed is geladen
3. Selecteer welke velden je wilt optimaliseren (titels, beschrijvingen, of beide)
4. Klik op **"🚀 Start Optimalisatie"**

### 5. Download resultaten

Na de optimalisatie kun je twee versies downloaden:
- **Volledige Resultaten**: Alle data inclusief statistieken en pogingen
- **Overzicht**: Een schone versie met alleen de essentiële kolommen

## Voorbeeld Gebruik 📝

Een voorbeeld CSV bestand is meegeleverd: `example_meta_tags.csv`

Dit bestand bevat verschillende scenario's:
- Titels en beschrijvingen die te lang zijn
- Titels en beschrijvingen die te kort zijn
- Verschillende producttypen

## Hoe het werkt 🔧

1. **Upload**: Je uploadt een CSV met je meta-tags
2. **Analyse**: Voor elke rij wordt de originele lengte gecontroleerd
3. **Optimalisatie**: Claude AI herschrijft de tekst naar de juiste lengte
4. **Validatie**: De tool controleert of de nieuwe lengte correct is
5. **Retry**: Als de lengte niet correct is, wordt Claude opnieuw gevraagd (tot max pogingen)
6. **Rapportage**: Je krijgt gedetailleerde statistieken en kunt de resultaten downloaden

## Resultaat Kolommen 📊

Na optimalisatie krijg je deze extra kolommen:

Voor titels:
- `title_optimized` - De geoptimaliseerde titel
- `title_length` - Aantal karakters
- `title_attempts` - Aantal pogingen nodig
- `title_success` - Of de optimalisatie geslaagd is

Voor beschrijvingen:
- `description_optimized` - De geoptimaliseerde beschrijving
- `description_length` - Aantal karakters
- `description_attempts` - Aantal pogingen nodig
- `description_success` - Of de optimalisatie geslaagd is

## Tips voor Beste Resultaten 💪

1. **Goede Prompt**: Pas de custom prompt aan voor je specifieke doelgroep
2. **Voldoende Context**: Geef Claude genoeg context in de originele tekst
3. **Max Retries**: Gebruik 3-5 retries voor de beste resultaten
4. **Batch Grootte**: Voor grote batches (>100 items), verwerk in kleinere groepen
5. **Review**: Controleer altijd de mislukte items en pas handmatig aan indien nodig

## Kosten 💰

Deze tool gebruikt de Claude API, wat betekent dat er kosten verbonden zijn aan het gebruik:
- **Model**: Claude 3.5 Sonnet
- **Kosten**: Zie [Anthropic Pricing](https://www.anthropic.com/pricing)
- **Schatting**: Voor een batch van 100 meta-tags, verwacht ~$0.10-$0.30 (afhankelijk van lengte en retries)

## Veelgestelde Vragen ❓

**Q: Wat als de optimalisatie mislukt?**
A: Items die niet de juiste lengte bereiken na max retries worden gemarkeerd met `success = False`. Deze kun je handmatig aanpassen of opnieuw verwerken met een aangepaste prompt.

**Q: Kan ik de lengte-eisen aanpassen?**
A: Ja! In de sidebar kun je de min/max lengtes voor zowel titels als beschrijvingen aanpassen.

**Q: Worden mijn originele data bewaard?**
A: Ja, de originele kolommen blijven behouden en de geoptimaliseerde versies worden toegevoegd in nieuwe kolommen.

**Q: Kan ik dit ook voor andere talen gebruiken?**
A: Ja! Pas gewoon de custom prompt aan om Claude te instrueren in de gewenste taal te schrijven.

**Q: Hoeveel items kan ik per keer verwerken?**
A: Er is geen harde limiet, maar voor grote batches (>500 items) is het aan te raden om deze op te splitsen voor betere performance.

## Troubleshooting 🔧

**"API Key fout"**
- Controleer of je API key correct is
- Zorg dat je key voldoende credits heeft
- Check je key permissions in de Anthropic Console

**"CSV kan niet worden geladen"**
- Controleer of je bestand UTF-8 encoded is
- Zorg dat de kolommen `title` en/of `description` heten
- Check of er geen rare karakters in de CSV staan

**"Optimalisatie duurt lang"**
- Claude API heeft rate limits, grote batches kunnen tijd kosten
- Overweeg kleinere batches of hogere max retries verlagen

## Licentie 📄

Deze tool is gemaakt voor intern gebruik. Zie de licentie van Anthropic voor API gebruik voorwaarden.

## Support 💬

Voor vragen of problemen, neem contact op met de developer of open een issue in de repository.

---

Gemaakt met ❤️ en Claude AI
