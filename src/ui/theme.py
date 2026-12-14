"""Custom Gradio theme and editorial CSS for the AI Meeting Minutes Generator.

Designed around a warm alabaster editorial aesthetic: serif display
headings paired with geometric sans-serif UI copy and monospace metadata.
"""

from __future__ import annotations

import gradio as gr


def build_theme() -> gr.themes.Base:
    """Build the application's custom Gradio theme."""
    return gr.themes.Soft(
        primary_hue=gr.themes.colors.neutral,
        secondary_hue=gr.themes.colors.stone,
        neutral_hue=gr.themes.colors.stone,
        font=(
            gr.themes.GoogleFont("Plus Jakarta Sans"),
            "ui-sans-serif",
            "system-ui",
            "sans-serif",
        ),
        font_mono=(
            gr.themes.GoogleFont("JetBrains Mono"),
            "ui-monospace",
            "Consolas",
            "monospace",
        ),
    ).set(
        body_background_fill="#F8F7F4",
        body_background_fill_dark="#F8F7F4",
        background_fill_primary="#FFFFFF",
        background_fill_primary_dark="#FFFFFF",
        background_fill_secondary="#F3F1EC",
        background_fill_secondary_dark="#F3F1EC",
        block_background_fill="#FFFFFF",
        block_background_fill_dark="#FFFFFF",
        block_border_color="#EAE7E1",
        block_border_color_dark="#EAE7E1",
        block_border_width="1px",
        block_radius="18px",
        block_shadow="0 8px 30px -16px rgba(20, 20, 18, 0.08)",
        body_text_color="#171717",
        body_text_color_dark="#171717",
        body_text_color_subdued="#6F6D68",
        body_text_color_subdued_dark="#6F6D68",
        button_primary_background_fill="#111111",
        button_primary_background_fill_hover="#2A2A28",
        button_primary_text_color="#FFFFFF",
        button_secondary_background_fill="#FFFFFF",
        button_secondary_background_fill_hover="#F3F1EC",
        button_secondary_border_color="#E5E2DC",
        button_secondary_text_color="#171717",
        input_background_fill="#F4F2EE",
        input_border_color="#E7E4DD",
        input_radius="14px",
    )


CUSTOM_CSS: str = """
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
    --ed-bg: #F8F7F4;
    --ed-surface: #FFFFFF;
    --ed-surface-soft: #F4F2EE;
    --ed-border: #EAE7E1;
    --ed-border-strong: #171717;
    --ed-ink: #171717;
    --ed-muted: #6F6D68;
    --ed-serif: 'Instrument Serif', Georgia, 'Times New Roman', serif;
    --ed-sans: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif;
    --ed-mono: 'JetBrains Mono', ui-monospace, monospace;
}

body, .gradio-container {
    background-color: var(--ed-bg) !important;
    color: var(--ed-ink) !important;
    font-family: var(--ed-sans) !important;
    max-width: 100% !important;
    padding: 0 !important;
    margin: 0 !important;
}

.gradio-container > .main,
.gradio-container .contain {
    max-width: 100% !important;
    padding: 0 !important;
}

footer.svelte-1rjrywb,
.gradio-container footer {
    display: none !important;
}

/* =========================================================
   Top Navigation Bar
   ========================================================= */
.cadence-nav-wrap {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px 28px 8px 28px;
}

.cadence-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
}

.cadence-brand {
    font-family: var(--ed-sans);
    font-weight: 700;
    font-size: 1.15rem;
    letter-spacing: -0.02em;
    color: var(--ed-ink);
    display: inline-flex;
    align-items: center;
    gap: 2px;
    text-decoration: none;
}

.cadence-brand sup {
    font-size: 0.65rem;
    font-weight: 600;
    margin-left: 1px;
}

.cadence-nav-pills {
    display: inline-flex;
    align-items: center;
    background: #FFFFFF;
    border: 1px solid var(--ed-border);
    border-radius: 999px;
    padding: 4px;
    box-shadow: 0 4px 16px -8px rgba(0, 0, 0, 0.08);
    gap: 2px;
}

.cadence-nav-pill {
    font-size: 0.82rem;
    font-weight: 500;
    color: var(--ed-muted);
    padding: 7px 16px;
    border-radius: 999px;
    cursor: pointer;
    text-decoration: none;
    transition: all 0.18s ease;
    border: none;
    background: transparent;
}

.cadence-nav-pill:hover {
    color: var(--ed-ink);
}

.cadence-nav-pill.active {
    background: #F3F1EC;
    color: var(--ed-ink);
    font-weight: 600;
}

.cadence-cta-black {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: #111111;
    color: #FFFFFF !important;
    font-size: 0.84rem;
    font-weight: 600;
    padding: 10px 18px;
    border-radius: 999px;
    border: none;
    cursor: pointer;
    text-decoration: none;
    transition: transform 0.15s ease, background 0.15s ease;
    box-shadow: 0 6px 18px -6px rgba(17, 17, 17, 0.35);
}

.cadence-cta-black:hover {
    background: #282825;
    transform: translateY(-1px);
}

.cadence-cta-white {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: #FFFFFF;
    color: var(--ed-ink) !important;
    font-size: 0.84rem;
    font-weight: 600;
    padding: 10px 18px;
    border-radius: 999px;
    border: 1px solid #E3E0D8;
    cursor: pointer;
    text-decoration: none;
    transition: all 0.15s ease;
}

.cadence-cta-white:hover {
    background: #F4F2EE;
}

/* =========================================================
   Hero Section
   ========================================================= */
.cadence-hero {
    max-width: 1200px;
    margin: 0 auto;
    padding: 26px 28px 34px 28px;
    position: relative;
}

.cadence-hero-grid {
    display: grid;
    grid-template-columns: 240px minmax(360px, 1fr) 240px;
    align-items: center;
    gap: 20px;
    position: relative;
}

.cadence-hero-center {
    text-align: center;
    position: relative;
    z-index: 2;
}

.cadence-hero-title {
    font-family: var(--ed-serif) !important;
    font-size: clamp(2.85rem, 4.8vw, 4.25rem) !important;
    line-height: 1.02 !important;
    letter-spacing: -0.02em !important;
    font-weight: 400 !important;
    color: var(--ed-ink) !important;
    margin: 0 0 14px 0 !important;
}

.cadence-hero-title em {
    font-style: italic;
}

.cadence-hero-sub {
    max-width: 470px;
    margin: 0 auto 22px auto;
    font-size: 0.96rem;
    line-height: 1.55;
    color: var(--ed-muted);
}

.cadence-hero-actions {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    flex-wrap: wrap;
}

.hero-float-card {
    background: #FFFFFF;
    border: 1px solid var(--ed-border);
    border-radius: 18px;
    padding: 16px 18px;
    box-shadow: 0 14px 34px -18px rgba(20, 20, 18, 0.16);
    position: relative;
    z-index: 2;
}

.hero-float-left {
    transform: rotate(-3deg);
}

.hero-float-right {
    transform: rotate(2.5deg);
}

.hero-card-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
}

.hero-lime-badge {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: #E8F8C8;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.95rem;
    color: #365314;
}

.hero-mono-stat {
    font-family: var(--ed-mono);
    font-size: 0.72rem;
    color: var(--ed-muted);
}

.hero-card-title {
    font-weight: 600;
    font-size: 0.92rem;
    color: var(--ed-ink);
    margin: 0 0 4px 0;
}

.hero-card-desc {
    font-size: 0.78rem;
    line-height: 1.45;
    color: var(--ed-muted);
    margin: 0;
}

.avatar-stack {
    display: inline-flex;
    align-items: center;
}

.avatar-dot {
    width: 26px;
    height: 26px;
    border-radius: 999px;
    border: 2px solid #FFFFFF;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.68rem;
    font-weight: 700;
    color: #FFFFFF;
    margin-left: -7px;
}

.avatar-dot:first-child {
    margin-left: 0;
}

.avatar-plus {
    width: 24px;
    height: 24px;
    border-radius: 999px;
    background: #F3F1EC;
    color: var(--ed-muted);
    border: 2px solid #FFFFFF;
    font-size: 0.72rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-left: -6px;
}

.hero-stamp-badge {
    position: absolute;
    top: 4px;
    right: 28px;
    width: 68px;
    height: 68px;
    border-radius: 999px;
    border: 1px dashed #D6D2C9;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: var(--ed-mono);
    font-size: 0.54rem;
    letter-spacing: 0.06em;
    color: #7E7B74;
    text-align: center;
    line-height: 1.2;
    pointer-events: none;
}

/* =========================================================
   Main 2-Column Workspace
   ========================================================= */
#cadence-workspace {
    max-width: 1200px !important;
    margin: 0 auto !important;
    padding: 0 28px 36px 28px !important;
    gap: 22px !important;
}

.ed-panel {
    background: #FFFFFF !important;
    border: 1px solid var(--ed-border) !important;
    border-radius: 22px !important;
    padding: 20px 22px !important;
    box-shadow: 0 12px 34px -20px rgba(20, 20, 18, 0.12) !important;
}

.ed-card-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 12px;
}

.ed-card-title {
    font-family: var(--ed-serif);
    font-size: 1.55rem;
    font-weight: 400;
    line-height: 1.1;
    color: var(--ed-ink);
    margin: 0;
}

.ed-card-subtitle {
    font-size: 0.8rem;
    color: var(--ed-muted);
    margin-top: 3px;
}

.ed-sparkle-badge {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: #ECE6FF;
    color: #5B3FD6;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}

/* Textareas & inputs inside New minutes */
#notes-input textarea {
    background: #F6F4F0 !important;
    border: 1px solid #EAE7E0 !important;
    border-radius: 14px !important;
    font-size: 0.86rem !important;
    color: var(--ed-ink) !important;
    padding: 12px 14px !important;
}

#notes-input textarea::placeholder {
    color: #9A968E !important;
}

#synthesize-btn {
    background: #111111 !important;
    color: #FFFFFF !important;
    border-radius: 999px !important;
    font-weight: 600 !important;
    font-size: 0.84rem !important;
    padding: 10px 18px !important;
    border: none !important;
    box-shadow: 0 6px 18px -8px rgba(17, 17, 17, 0.45) !important;
}

#synthesize-btn:hover {
    background: #282825 !important;
}

#clear-btn {
    background: #FFFFFF !important;
    color: var(--ed-muted) !important;
    border: 1px solid #E5E2DC !important;
    border-radius: 999px !important;
    font-size: 0.82rem !important;
}

/* Recent meetings selector */
.recent-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 14px;
    border-radius: 14px;
    border: 1px solid #ECE9E2;
    background: #FFFFFF;
    margin-bottom: 8px;
    transition: all 0.15s ease;
}

.recent-item.active {
    border: 1.5px solid #171717;
    background: #FDFCFA;
    box-shadow: 0 4px 14px -8px rgba(0, 0, 0, 0.1);
}

.recent-item-title {
    font-weight: 600;
    font-size: 0.86rem;
    color: var(--ed-ink);
}

.recent-item-meta {
    font-family: var(--ed-mono);
    font-size: 0.72rem;
    color: var(--ed-muted);
    margin-top: 2px;
}

.recent-item-right {
    text-align: right;
    font-family: var(--ed-mono);
    font-size: 0.72rem;
    color: var(--ed-muted);
}

/* =========================================================
   Right Detail Card
   ========================================================= */
.detail-top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 10px;
}

.detail-meta-left {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
}

.ai-verified-pill {
    background: #E8F8C8;
    color: #365314;
    font-size: 0.74rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 999px;
}

.detail-mono-meta {
    font-family: var(--ed-mono);
    font-size: 0.76rem;
    color: var(--ed-muted);
}

.detail-serif-title {
    font-family: var(--ed-serif);
    font-size: 2.35rem;
    font-weight: 400;
    line-height: 1.1;
    color: var(--ed-ink);
    margin: 4px 0 18px 0;
}

/* Segmented tabs */
#detail-tabs .tab-nav {
    display: inline-flex !important;
    background: #F4F2EE !important;
    border-radius: 999px !important;
    padding: 4px !important;
    border: none !important;
    margin-bottom: 18px !important;
    gap: 4px !important;
}

#detail-tabs .tab-nav button {
    border-radius: 999px !important;
    border: none !important;
    padding: 7px 16px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    color: var(--ed-muted) !important;
    background: transparent !important;
}

#detail-tabs .tab-nav button.selected {
    background: #FFFFFF !important;
    color: var(--ed-ink) !important;
    font-weight: 600 !important;
    box-shadow: 0 2px 8px -2px rgba(0, 0, 0, 0.08) !important;
}

/* 3 Summary Cards */
.summary-cards-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 22px;
}

.summary-pill-card {
    background: #F8F7F4;
    border: 1px solid #ECE9E2;
    border-radius: 16px;
    padding: 14px 16px;
}

.summary-pill-head {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
}

.summary-icon {
    width: 26px;
    height: 26px;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.78rem;
}

.summary-icon.lime {
    background: #E8F8C8;
    color: #365314;
}

.summary-icon.lavender {
    background: #ECE6FF;
    color: #5B3FD6;
}

.summary-icon.peach {
    background: #FFEBD8;
    color: #9A4A12;
}

.summary-pill-label {
    font-weight: 600;
    font-size: 0.84rem;
    color: var(--ed-ink);
}

.summary-pill-text {
    font-size: 0.82rem;
    line-height: 1.48;
    color: #4A4843;
    margin: 0;
}

.section-heading-sm {
    font-weight: 600;
    font-size: 0.92rem;
    color: var(--ed-ink);
    margin: 0 0 8px 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.exec-summary-body {
    font-size: 0.88rem;
    line-height: 1.65;
    color: #4A4843;
    margin-bottom: 22px;
}

/* Action items table/list */
.action-list-wrap {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.action-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 11px 14px;
    border-radius: 13px;
    border: 1px solid #ECE9E2;
    background: #FFFFFF;
}

.action-row-left {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 0.86rem;
    color: var(--ed-ink);
}

.action-row-left.done {
    color: var(--ed-muted);
    text-decoration: line-through;
}

.action-check {
    width: 18px;
    height: 18px;
    border-radius: 999px;
    border: 1.5px solid #C8C4BC;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.65rem;
    flex-shrink: 0;
}

.action-check.checked {
    background: #111111;
    border-color: #111111;
    color: #FFFFFF;
}

.action-row-right {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: var(--ed-mono);
    font-size: 0.74rem;
    color: var(--ed-muted);
    flex-shrink: 0;
}

/* =========================================================
   Footer
   ========================================================= */
.cadence-footer {
    max-width: 1200px;
    margin: 0 auto;
    padding: 18px 28px 34px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
    border-top: 1px solid #ECE9E2;
}

.cadence-footer-left {
    display: flex;
    flex-direction: column;
    gap: 8px;
    font-size: 0.78rem;
    color: var(--ed-muted);
}

.cadence-footer-right {
    text-align: right;
    font-size: 0.8rem;
    color: var(--ed-muted);
}

@media (max-width: 960px) {
    .cadence-hero-grid {
        grid-template-columns: 1fr;
    }
    .hero-float-left,
    .hero-float-right,
    .hero-stamp-badge {
        display: none;
    }
    .summary-cards-grid {
        grid-template-columns: 1fr;
    }
}
"""
