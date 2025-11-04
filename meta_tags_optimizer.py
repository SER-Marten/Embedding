import streamlit as st
import pandas as pd
import anthropic
import time
from typing import Dict, List, Tuple
import io

# Google's aanbevolen lengtes voor meta-tags
META_TITLE_MIN = 50
META_TITLE_MAX = 60
META_DESCRIPTION_MIN = 150
META_DESCRIPTION_MAX = 160

class MetaTagsOptimizer:
    """Optimaliseert meta-tags met Claude API"""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

    def check_length(self, text: str, min_length: int, max_length: int) -> Tuple[bool, int]:
        """Controleert of de tekst binnen de juiste lengte valt"""
        length = len(text)
        is_valid = min_length <= length <= max_length
        return is_valid, length

    def optimize_text(self, text: str, field_type: str, custom_prompt: str,
                     min_length: int, max_length: int, max_retries: int = 3) -> Dict:
        """
        Optimaliseert een meta-tag met retry logica

        Returns:
            Dict met 'optimized_text', 'length', 'attempts', 'success'
        """

        for attempt in range(1, max_retries + 1):
            try:
                # Bouw de prompt
                system_prompt = f"""Je bent een SEO expert die gespecialiseerd is in het optimaliseren van meta-tags voor Google.

BELANGRIJKE REGELS:
- De {field_type} MOET tussen {min_length} en {max_length} karakters zijn
- Behoud de kernboodschap en het product/dienst
- Maak het aantrekkelijk voor zoekmachine gebruikers
- Gebruik actieve taal en call-to-actions waar mogelijk
- De tekst mag worden ingekort, maar het product moet zichtbaar blijven

Geef ALLEEN de geoptimaliseerde tekst terug, zonder uitleg of aanhalingstekens."""

                user_prompt = f"""{custom_prompt}

Originele {field_type}: {text}

Herschrijf deze {field_type} naar exact {min_length}-{max_length} karakters.
Huidige lengte: {len(text)} karakters.

Geef alleen de geoptimaliseerde tekst terug."""

                # Roep Claude API aan
                message = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=500,
                    temperature=0.7,
                    system=system_prompt,
                    messages=[
                        {"role": "user", "content": user_prompt}
                    ]
                )

                optimized_text = message.content[0].text.strip()

                # Verwijder eventuele aanhalingstekens
                optimized_text = optimized_text.strip('"').strip("'")

                # Controleer lengte
                is_valid, length = self.check_length(optimized_text, min_length, max_length)

                if is_valid:
                    return {
                        'optimized_text': optimized_text,
                        'length': length,
                        'attempts': attempt,
                        'success': True,
                        'original_length': len(text)
                    }
                elif attempt < max_retries:
                    # Nog een poging
                    time.sleep(0.5)  # Kleine pauze tussen pogingen
                    continue
                else:
                    # Max retries bereikt, geef terug wat we hebben
                    return {
                        'optimized_text': optimized_text,
                        'length': length,
                        'attempts': attempt,
                        'success': False,
                        'original_length': len(text)
                    }

            except Exception as e:
                if attempt < max_retries:
                    time.sleep(1)
                    continue
                else:
                    return {
                        'optimized_text': text,
                        'length': len(text),
                        'attempts': attempt,
                        'success': False,
                        'error': str(e),
                        'original_length': len(text)
                    }

        return {
            'optimized_text': text,
            'length': len(text),
            'attempts': max_retries,
            'success': False,
            'original_length': len(text)
        }

def main():
    st.set_page_config(
        page_title="Meta Tags Optimizer",
        page_icon="🔍",
        layout="wide"
    )

    st.title("🔍 Meta Tags Optimizer met Claude AI")
    st.markdown("Optimaliseer je meta-descriptions en meta-titels automatisch naar de juiste lengte voor Google")

    # Sidebar voor configuratie
    with st.sidebar:
        st.header("⚙️ Configuratie")

        # API Key input
        api_key = st.text_input(
            "Claude API Key",
            type="password",
            help="Voer je Anthropic API key in"
        )

        st.divider()

        # Prompt configuratie
        st.subheader("Prompt Instellingen")
        custom_prompt = st.text_area(
            "Aangepaste prompt instructies",
            value="Optimaliseer deze meta-tag voor Nederlandse gebruikers. Houd het professioneel en aantrekkelijk.",
            height=100,
            help="Voeg extra instructies toe voor Claude"
        )

        st.divider()

        # Lengte instellingen
        st.subheader("Lengte Instellingen")

        col1, col2 = st.columns(2)
        with col1:
            title_min = st.number_input("Titel Min", value=META_TITLE_MIN, min_value=30, max_value=70)
            title_max = st.number_input("Titel Max", value=META_TITLE_MAX, min_value=30, max_value=70)

        with col2:
            desc_min = st.number_input("Beschrijving Min", value=META_DESCRIPTION_MIN, min_value=100, max_value=200)
            desc_max = st.number_input("Beschrijving Max", value=META_DESCRIPTION_MAX, min_value=100, max_value=200)

        st.divider()

        # Retry instellingen
        max_retries = st.slider(
            "Max pogingen per item",
            min_value=1,
            max_value=5,
            value=3,
            help="Hoeveel keer moet Claude proberen de juiste lengte te bereiken?"
        )

        st.divider()

        # Info sectie
        st.info("""
        **Google aanbevelingen:**
        - Meta titel: 50-60 karakters
        - Meta beschrijving: 150-160 karakters

        **CSV formaat:**
        Kolommen: `title`, `description` (optioneel: `url`, `product`)
        """)

    # Main content area
    if not api_key:
        st.warning("⚠️ Voer eerst je Claude API key in de sidebar in om te beginnen.")
        return

    # File upload
    st.header("📁 Upload je CSV bestand")
    uploaded_file = st.file_uploader(
        "Kies een CSV bestand",
        type=['csv'],
        help="Upload een CSV met kolommen 'title' en/of 'description'"
    )

    if uploaded_file is not None:
        try:
            # Lees CSV
            df = pd.read_csv(uploaded_file)

            st.success(f"✅ Bestand geladen: {len(df)} rijen gevonden")

            # Toon preview
            with st.expander("📋 Data preview", expanded=True):
                st.dataframe(df.head(10), use_container_width=True)

            # Valideer kolommen
            has_title = 'title' in df.columns
            has_description = 'description' in df.columns

            if not has_title and not has_description:
                st.error("❌ CSV moet minstens een 'title' of 'description' kolom bevatten!")
                return

            # Kies welke velden te optimaliseren
            st.header("🎯 Selecteer velden om te optimaliseren")
            col1, col2 = st.columns(2)

            with col1:
                optimize_titles = st.checkbox("Optimaliseer Titels", value=has_title, disabled=not has_title)
            with col2:
                optimize_descriptions = st.checkbox("Optimaliseer Beschrijvingen", value=has_description, disabled=not has_description)

            if not optimize_titles and not optimize_descriptions:
                st.warning("⚠️ Selecteer minstens één veld om te optimaliseren.")
                return

            # Start knop
            if st.button("🚀 Start Optimalisatie", type="primary", use_container_width=True):
                optimizer = MetaTagsOptimizer(api_key)

                # Maak kopie van dataframe voor resultaten
                result_df = df.copy()

                # Voeg resultaat kolommen toe
                if optimize_titles:
                    result_df['title_optimized'] = ''
                    result_df['title_length'] = 0
                    result_df['title_attempts'] = 0
                    result_df['title_success'] = False

                if optimize_descriptions:
                    result_df['description_optimized'] = ''
                    result_df['description_length'] = 0
                    result_df['description_attempts'] = 0
                    result_df['description_success'] = False

                # Progress tracking
                total_items = len(df)
                total_tasks = (optimize_titles + optimize_descriptions) * total_items

                progress_bar = st.progress(0)
                status_text = st.empty()

                current_task = 0

                # Statistieken containers
                stats_col1, stats_col2, stats_col3 = st.columns(3)
                success_count = stats_col1.empty()
                failed_count = stats_col2.empty()
                avg_attempts = stats_col3.empty()

                successes = 0
                failures = 0
                total_attempts = 0

                # Verwerk elke rij
                for idx, row in df.iterrows():
                    # Optimaliseer titel
                    if optimize_titles and pd.notna(row.get('title')):
                        status_text.text(f"Optimaliseren titel {idx + 1}/{total_items}...")

                        result = optimizer.optimize_text(
                            text=str(row['title']),
                            field_type="meta-titel",
                            custom_prompt=custom_prompt,
                            min_length=title_min,
                            max_length=title_max,
                            max_retries=max_retries
                        )

                        result_df.at[idx, 'title_optimized'] = result['optimized_text']
                        result_df.at[idx, 'title_length'] = result['length']
                        result_df.at[idx, 'title_attempts'] = result['attempts']
                        result_df.at[idx, 'title_success'] = result['success']

                        if result['success']:
                            successes += 1
                        else:
                            failures += 1
                        total_attempts += result['attempts']

                        current_task += 1
                        progress_bar.progress(current_task / total_tasks)

                    # Optimaliseer beschrijving
                    if optimize_descriptions and pd.notna(row.get('description')):
                        status_text.text(f"Optimaliseren beschrijving {idx + 1}/{total_items}...")

                        result = optimizer.optimize_text(
                            text=str(row['description']),
                            field_type="meta-beschrijving",
                            custom_prompt=custom_prompt,
                            min_length=desc_min,
                            max_length=desc_max,
                            max_retries=max_retries
                        )

                        result_df.at[idx, 'description_optimized'] = result['optimized_text']
                        result_df.at[idx, 'description_length'] = result['length']
                        result_df.at[idx, 'description_attempts'] = result['attempts']
                        result_df.at[idx, 'description_success'] = result['success']

                        if result['success']:
                            successes += 1
                        else:
                            failures += 1
                        total_attempts += result['attempts']

                        current_task += 1
                        progress_bar.progress(current_task / total_tasks)

                    # Update statistieken
                    success_count.metric("✅ Succesvol", successes)
                    failed_count.metric("❌ Mislukt", failures)
                    avg_attempts.metric("📊 Gem. pogingen", f"{total_attempts / (successes + failures):.1f}" if (successes + failures) > 0 else "0")

                progress_bar.progress(1.0)
                status_text.text("✅ Optimalisatie voltooid!")

                # Toon resultaten
                st.header("📊 Resultaten")

                # Statistieken samenvatting
                st.subheader("Samenvatting")
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Totaal items", total_items)
                col2.metric("Succesvol", successes, delta=f"{successes/total_tasks*100:.1f}%" if total_tasks > 0 else "0%")
                col3.metric("Mislukt", failures)
                col4.metric("Gemiddeld pogingen", f"{total_attempts / total_tasks:.1f}" if total_tasks > 0 else "0")

                # Toon resultaten tabel
                st.subheader("Geoptimaliseerde Data")

                # Maak display dataframe met kleuren
                st.dataframe(result_df, use_container_width=True)

                # Download opties
                st.subheader("💾 Download Resultaten")

                # Converteer naar CSV
                csv_buffer = io.StringIO()
                result_df.to_csv(csv_buffer, index=False)
                csv_data = csv_buffer.getvalue()

                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        label="📥 Download Volledige Resultaten (CSV)",
                        data=csv_data,
                        file_name=f"meta_tags_optimized_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

                # Maak een clean versie (alleen geoptimaliseerde kolommen)
                clean_columns = []
                if 'url' in df.columns:
                    clean_columns.append('url')
                if 'product' in df.columns:
                    clean_columns.append('product')
                if optimize_titles:
                    clean_columns.extend(['title', 'title_optimized', 'title_length', 'title_success'])
                if optimize_descriptions:
                    clean_columns.extend(['description', 'description_optimized', 'description_length', 'description_success'])

                clean_df = result_df[clean_columns]
                clean_csv_buffer = io.StringIO()
                clean_df.to_csv(clean_csv_buffer, index=False)
                clean_csv_data = clean_csv_buffer.getvalue()

                with col2:
                    st.download_button(
                        label="📥 Download Overzicht (CSV)",
                        data=clean_csv_data,
                        file_name=f"meta_tags_summary_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

                # Toon mislukte items als die er zijn
                if failures > 0:
                    st.subheader("⚠️ Items die aandacht nodig hebben")

                    failed_items = []
                    for idx, row in result_df.iterrows():
                        if optimize_titles and not row.get('title_success', True):
                            failed_items.append({
                                'Index': idx,
                                'Type': 'Titel',
                                'Origineel': row.get('title', ''),
                                'Geoptimaliseerd': row.get('title_optimized', ''),
                                'Lengte': row.get('title_length', 0)
                            })
                        if optimize_descriptions and not row.get('description_success', True):
                            failed_items.append({
                                'Index': idx,
                                'Type': 'Beschrijving',
                                'Origineel': row.get('description', ''),
                                'Geoptimaliseerd': row.get('description_optimized', ''),
                                'Lengte': row.get('description_length', 0)
                            })

                    if failed_items:
                        failed_df = pd.DataFrame(failed_items)
                        st.dataframe(failed_df, use_container_width=True)

        except Exception as e:
            st.error(f"❌ Fout bij verwerken van bestand: {str(e)}")
            import traceback
            st.code(traceback.format_exc())

if __name__ == "__main__":
    main()
