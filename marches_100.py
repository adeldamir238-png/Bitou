"""Univers multi-actifs (100 actifs) pour l'entraînement du Jumeau Numérique.

Couvre : Crypto (20), Actions Tech/IA (25), Matières Premières (20),
Actifs Privés/Pre-IPO (10), Marchés de Prédiction (15) et Indices/Macro (10).
"""
import math

# Format : (symbole, nom, categorie, prix_initial, volatilite_jour, drift_annuel, beta_cycle)
CATALOGUE_100 = [
    # --- 1. CRYPTO-ACTIFS (20) ---
    ("BTC", "Bitcoin", "crypto", 46962.0, 0.032, 0.35, 1.0),
    ("ETH", "Ethereum", "crypto", 2850.0, 0.038, 0.30, 1.15),
    ("XRP", "Ripple XRP", "crypto", 1.45, 0.045, 0.25, 1.10),
    ("SOL", "Solana", "crypto", 148.0, 0.052, 0.40, 1.30),
    ("ADA", "Cardano", "crypto", 0.68, 0.044, 0.20, 1.15),
    ("XDC", "XDC Network", "crypto", 0.075, 0.048, 0.28, 1.05),
    ("QNT", "Quant Overledger", "crypto", 98.0, 0.042, 0.32, 1.10),
    ("HYPE", "Hyperliquid", "crypto", 24.5, 0.060, 0.45, 1.35),
    ("LINK", "Chainlink", "crypto", 16.2, 0.043, 0.28, 1.15),
    ("AVAX", "Avalanche", "crypto", 31.0, 0.049, 0.26, 1.25),
    ("SUI", "Sui Network", "crypto", 2.90, 0.055, 0.38, 1.30),
    ("TAO", "Bittensor AI", "crypto", 420.0, 0.058, 0.42, 1.25),
    ("RENDER", "Render GPU", "crypto", 6.80, 0.054, 0.35, 1.20),
    ("ONDO", "Ondo RWA", "crypto", 1.15, 0.047, 0.33, 1.10),
    ("NEAR", "NEAR Protocol", "crypto", 4.60, 0.048, 0.27, 1.20),
    ("DOT", "Polkadot", "crypto", 5.80, 0.042, 0.18, 1.10),
    ("ATOM", "Cosmos", "crypto", 6.40, 0.041, 0.16, 1.05),
    ("ALGO", "Algorand", "crypto", 0.24, 0.045, 0.19, 1.10),
    ("HBAR", "Hedera", "crypto", 0.19, 0.046, 0.25, 1.10),
    ("XLM", "Stellar", "crypto", 0.28, 0.043, 0.22, 1.05),

    # --- 2. ACTIONS TECH & IA (25) ---
    ("NVDA", "NVIDIA", "tech", 138.0, 0.028, 0.32, 0.85),
    ("PLTR", "Palantir", "tech", 68.0, 0.034, 0.30, 0.80),
    ("TSLA", "Tesla", "tech", 295.0, 0.035, 0.24, 0.90),
    ("GOOGL", "Alphabet Google", "tech", 182.0, 0.018, 0.18, 0.65),
    ("MSFT", "Microsoft", "tech", 435.0, 0.015, 0.16, 0.60),
    ("AAPL", "Apple", "tech", 228.0, 0.015, 0.15, 0.55),
    ("AMZN", "Amazon", "tech", 205.0, 0.019, 0.18, 0.65),
    ("META", "Meta Platforms", "tech", 585.0, 0.022, 0.22, 0.70),
    ("AMD", "AMD", "tech", 142.0, 0.029, 0.24, 0.80),
    ("AVGO", "Broadcom", "tech", 178.0, 0.024, 0.25, 0.75),
    ("ARM", "Arm Holdings", "tech", 145.0, 0.032, 0.26, 0.80),
    ("TSM", "TSMC", "tech", 192.0, 0.021, 0.22, 0.70),
    ("ASML", "ASML", "tech", 740.0, 0.022, 0.20, 0.70),
    ("SMCI", "Super Micro", "tech", 44.0, 0.045, 0.22, 0.90),
    ("ORCL", "Oracle", "tech", 168.0, 0.019, 0.18, 0.60),
    ("CRM", "Salesforce", "tech", 315.0, 0.020, 0.16, 0.60),
    ("SNOW", "Snowflake", "tech", 155.0, 0.028, 0.18, 0.75),
    ("NET", "Cloudflare", "tech", 98.0, 0.029, 0.22, 0.75),
    ("CRWD", "CrowdStrike", "tech", 345.0, 0.026, 0.23, 0.70),
    ("PANW", "Palo Alto Net.", "tech", 370.0, 0.021, 0.20, 0.65),
    ("UBER", "Uber Tech", "tech", 74.0, 0.023, 0.19, 0.65),
    ("COIN", "Coinbase", "tech", 215.0, 0.046, 0.30, 1.25),
    ("MSTR", "Strategy (BTC)", "tech", 280.0, 0.055, 0.38, 1.45),
    ("IONQ", "IonQ Quantum", "tech", 28.0, 0.048, 0.28, 0.85),
    ("RKLB", "Rocket Lab", "tech", 22.0, 0.044, 0.28, 0.80),

    # --- 3. MATIÈRES PREMIÈRES & MÉTAUX (20) ---
    ("XAU", "Or (Once)", "matieres", 2680.0, 0.009, 0.11, -0.20),
    ("XAG", "Argent (Once)", "matieres", 31.5, 0.018, 0.14, 0.10),
    ("WTI", "Pétrole WTI", "matieres", 71.0, 0.022, 0.06, 0.35),
    ("COPPER", "Cuivre (Tonne)", "matieres", 9450.0, 0.015, 0.12, 0.45),
    ("NATGAS", "Gaz Naturel", "matieres", 2.85, 0.036, 0.05, 0.20),
    ("URANIUM", "Uranium U3O8", "matieres", 82.0, 0.019, 0.18, 0.40),
    ("LITHIUM", "Lithium Carbonate", "matieres", 11200.0, 0.024, 0.12, 0.50),
    ("PLAT", "Platine", "matieres", 980.0, 0.015, 0.08, 0.15),
    ("PALL", "Palladium", "matieres", 1020.0, 0.021, 0.05, 0.20),
    ("NICKEL", "Nickel", "matieres", 16200.0, 0.020, 0.09, 0.40),
    ("ALU", "Aluminium", "matieres", 2580.0, 0.014, 0.08, 0.35),
    ("COBALT", "Cobalt", "matieres", 24500.0, 0.018, 0.09, 0.40),
    ("WHEAT", "Blé", "matieres", 565.0, 0.019, 0.04, -0.05),
    ("CORN", "Maïs", "matieres", 430.0, 0.017, 0.04, -0.05),
    ("COFFEE", "Café Arabica", "matieres", 265.0, 0.022, 0.07, 0.05),
    ("COCOA", "Cacao", "matieres", 7800.0, 0.028, 0.08, 0.05),
    ("SUGAR", "Sucre", "matieres", 21.5, 0.018, 0.04, 0.00),
    ("COTTON", "Coton", "matieres", 72.0, 0.015, 0.04, 0.10),
    ("LUMBER", "Bois de construction", "matieres", 540.0, 0.024, 0.06, 0.30),
    ("REE", "Terres Rares (Indice)", "matieres", 115.0, 0.021, 0.15, 0.45),

    # --- 4. ACTIFS PRIVÉS / PRE-IPO (10) ---
    ("OPENAI", "OpenAI (Pre-IPO)", "prive", 157.0, 0.012, 0.40, 0.60),
    ("ANTHROPIC", "Anthropic (Pre-IPO)", "prive", 62.0, 0.013, 0.42, 0.60),
    ("SPACEX", "SpaceX (Pre-IPO)", "prive", 210.0, 0.011, 0.35, 0.55),
    ("XAI", "xAI (Pre-IPO)", "prive", 50.0, 0.015, 0.38, 0.65),
    ("STRIPE", "Stripe (Pre-IPO)", "prive", 70.0, 0.010, 0.22, 0.50),
    ("DATABRICKS", "Databricks (Pre-IPO)", "prive", 55.0, 0.011, 0.28, 0.55),
    ("ANDURIL", "Anduril Defense", "prive", 28.0, 0.012, 0.30, 0.30),
    ("SCALEAI", "Scale AI (Pre-IPO)", "prive", 18.0, 0.013, 0.32, 0.55),
    ("MISTRAL", "Mistral AI (Pre-IPO)", "prive", 12.0, 0.014, 0.36, 0.55),
    ("PERPLEXITY", "Perplexity AI", "prive", 9.0, 0.015, 0.35, 0.60),

    # --- 5. MARCHÉS DE PRÉDICTION (15 - cotes binaires 0.01$ à 0.99$) ---
    ("PM_FED_CUT", "Pred: Baisse taux Fed", "prediction", 0.55, 0.04, 0.0, 0.30),
    ("PM_INF_LOW", "Pred: Inflation < 2.5%", "prediction", 0.48, 0.03, 0.0, 0.20),
    ("PM_BTC_ATH", "Pred: Nouveau ATH BTC", "prediction", 0.52, 0.05, 0.0, 0.80),
    ("PM_AGI_2028", "Pred: Percée AGI < 2028", "prediction", 0.34, 0.03, 0.0, 0.40),
    ("PM_ROBOT_HOME", "Pred: 1M Robots Domestiques", "prediction", 0.41, 0.03, 0.0, 0.35),
    ("PM_SPACE_MARS", "Pred: Cargo Starship Mars", "prediction", 0.29, 0.03, 0.0, 0.25),
    ("PM_FUSION", "Pred: Réacteur Fusion Net+", "prediction", 0.18, 0.02, 0.0, 0.15),
    ("PM_RECESSION", "Pred: Récession US/UE", "prediction", 0.25, 0.04, 0.0, -0.70),
    ("PM_OIL_100", "Pred: Pétrole > 100$", "prediction", 0.22, 0.04, 0.0, -0.30),
    ("PM_GOLD_3500", "Pred: Or > 3 500$", "prediction", 0.44, 0.03, 0.0, -0.25),
    ("PM_QUANTUM", "Pred: Suprématie Quantique", "prediction", 0.31, 0.03, 0.0, 0.30),
    ("PM_RWA_1T", "Pred: Tokenisation > 1T$", "prediction", 0.62, 0.03, 0.0, 0.50),
    ("PM_CBDC", "Pred: Euro Numérique actif", "prediction", 0.46, 0.02, 0.0, 0.10),
    ("PM_SEMI_SHORT", "Pred: Pénurie Puces IA", "prediction", 0.37, 0.04, 0.0, 0.20),
    ("PM_SOL_ETF", "Pred: ETF Altcoins majeurs", "prediction", 0.58, 0.04, 0.0, 0.60),

    # --- 6. INDICES, DEVISES & OBLIGATIONS (10) ---
    ("SPX", "S&P 500", "macro", 5850.0, 0.010, 0.11, 0.50),
    ("NDX", "NASDAQ 100", "macro", 20400.0, 0.014, 0.15, 0.65),
    ("CAC40", "CAC 40 Paris", "macro", 7450.0, 0.011, 0.08, 0.45),
    ("DAX", "DAX Francfort", "macro", 19200.0, 0.011, 0.09, 0.45),
    ("NIKKEI", "Nikkei 225 Tokyo", "macro", 38500.0, 0.013, 0.10, 0.45),
    ("DXY", "Dollar Index", "macro", 104.5, 0.005, 0.01, -0.35),
    ("EURUSD", "EUR / USD", "macro", 1.08, 0.005, 0.00, 0.25),
    ("US10Y", "Taux US 10 ans (%)", "macro", 4.25, 0.015, 0.00, -0.20),
    ("VIX", "Indice Peur VIX", "macro", 16.5, 0.065, 0.00, -0.90),
    ("REIT", "Immobilier Mondial", "macro", 94.0, 0.011, 0.07, 0.30),
]

def simuler_marches_100(jour_int, var_btc_pct=0.0):
    """Calcule les prix des 100 actifs pour un jour donné en < 0.5 ms."""
    resultats = {}
    for idx, (sym, nom, cat, p0, vol, drift, beta) in enumerate(CATALOGUE_100):
        # Tendance composée + cycle sinusoïdal déterministe + influence macro du cycle BTC
        t_ans = jour_int / 365.0
        onde = math.sin(jour_int * (0.17 + idx * 0.013) + idx) * vol * 1.8
        choc_macro = (var_btc_pct / 100.0) * beta * 0.35
        if cat == "prediction":
            # Cote probabiliste bornée strictement entre 0.02$ et 0.98$
            prob = p0 + math.sin(jour_int * 0.09 + idx) * 0.18 + choc_macro * 0.2
            prix = round(max(0.02, min(0.98, prob)), 3)
        else:
            facteur = ((1.0 + drift) ** t_ans) * (1.0 + onde + choc_macro)
            prix = round(max(0.001, p0 * facteur), 4 if p0 < 5 else 2)
        resultats[sym] = {"nom": nom, "cat": cat, "prix": prix}
    return resultats
