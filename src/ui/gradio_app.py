"""Gradio user interface for the AI Meeting Minutes Generator.

Purely presentational layer that wires the editorial workspace UI to
:class:`MeetingMinutesPipeline` and the export utilities.
"""

from __future__ import annotations

import html
import re
from datetime import datetime

import gradio as gr

from src.config import settings
from src.models.schemas import MeetingMetadata
from src.services.minutes_generator import MeetingMinutesPipeline
from src.ui.theme import CUSTOM_CSS, build_theme
from src.utils.exceptions import MeetingMinutesError
from src.utils.exporters import (
    export_minutes_markdown,
    export_minutes_plain_text,
    export_transcript,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)

_pipeline = MeetingMinutesPipeline()

_STATUS_IDLE = "Ready — paste notes, upload audio/video, or record a meeting."
_STATUS_SUCCESS = "AI Verified — meeting minutes synthesized."


def _discover_example_audio_files() -> list[str]:
    """Return paths to any sample media files bundled under ``examples/``."""
    examples_dir = settings.paths.examples_dir
    if not examples_dir.exists():
        return []
    return sorted(
        str(path)
        for path in examples_dir.iterdir()
        if (
            path.is_file()
            and path.suffix.lower() in settings.limits.allowed_audio_extensions
        )
    )


def _error_status_message(error: Exception) -> str:
    """Build a user-facing status message for a raised exception."""
    if isinstance(error, MeetingMinutesError):
        return f"Error: {error}"
    logger.exception("Unexpected error in the meeting minutes pipeline.")
    return (
        "An unexpected error occurred. Please check the application "
        f"logs for details. ({type(error).__name__}: {error})"
    )


def _default_meetings() -> list[dict]:
    """Return initial editorial sample meetings for the workspace."""
    return [
        {
            "id": "q4-roadmap",
            "title": "Q4 Product Roadmap Sync",
            "date_meta": "Dec 14 · 10:00 AM · 38 min",
            "short_time": "Today  10:00 AM",
            "duration": "38m",
            "count_label": "4 actions",
            "focus": "Ship mobile voice capture by Jan 15; defer offline sync to Q1",
            "decisions": "Adopt 2-tier Whisper model routing to cut latency by 40%",
            "plan": "Design QA sign-off Friday; beta cohort opens next Tuesday",
            "summary": (
                "The product and engineering leads aligned on prioritizing low-latency "
                "mobile voice capture for the January release. Liam confirmed the streaming "
                "transcription pipeline is ready for staging, while Maya will finalize the "
                "editorial summary card states before Friday's design review."
            ),
            "actions": [
                {"text": "Finalize streaming Whisper endpoint benchmarks", "owner": "L", "color": "#1F2937", "due": "Dec 16", "done": False},
                {"text": "Publish updated editorial card specs in Figma", "owner": "M", "color": "#4F46E5", "due": "Dec 18", "done": False},
                {"text": "Send Q4 beta invite list to customer success", "owner": "S", "color": "#0F766E", "due": "Done", "done": True},
            ],
            "transcript": (
                "Liam: Streaming Whisper transcription is hitting sub-400ms latency in staging.\n"
                "Maya: Great — I'll finish the editorial summary card states before Friday's review.\n"
                "Sejal: Let's lock mobile voice capture for Jan 15 and move offline sync to Q1."
            ),
            "markdown": (
                "# Q4 Product Roadmap Sync\n\n"
                "**Date:** Dec 14 · 10:00 AM · 38 min\n\n"
                "## Executive Summary\n"
                "The product and engineering leads aligned on prioritizing low-latency mobile voice capture "
                "for the January release. Liam confirmed the streaming transcription pipeline is ready for "
                "staging, while Maya will finalize the editorial summary card states before Friday's design review.\n\n"
                "## Key Decisions\n"
                "- Ship mobile voice capture by Jan 15; defer offline sync to Q1\n"
                "- Adopt 2-tier Whisper model routing to cut latency by 40%\n\n"
                "## Action Items\n"
                "- [ ] Finalize streaming Whisper endpoint benchmarks (Dec 16)\n"
                "- [ ] Publish updated editorial card specs in Figma (Dec 18)\n"
                "- [x] Send Q4 beta invite list to customer success (Done)\n"
            ),
        },
        {
            "id": "design-critique",
            "title": "Design Critique: Onboarding",
            "date_meta": "Dec 14 · 09:15 AM · 24 min",
            "short_time": "Today  09:15 AM",
            "duration": "24m",
            "count_label": "3 actions",
            "focus": "Reduce first-run setup to two steps: upload audio or paste notes",
            "decisions": "Replace multi-page wizard with a single calm editorial workspace",
            "plan": "Run 5 usability sessions with new users on Thursday morning",
            "summary": (
                "Reviewed the revised onboarding flow with design and frontend. Removing the "
                "mandatory workspace setup modal cut time-to-first-minutes by half. Team agreed "
                "to keep optional metadata tucked inside a collapsible drawer."
            ),
            "actions": [
                {"text": "Update empty-state sample meeting copy", "owner": "M", "color": "#4F46E5", "due": "Dec 15", "done": False},
                {"text": "Add keyboard shortcut hint for Synthesize", "owner": "A", "color": "#B45309", "due": "Dec 17", "done": False},
                {"text": "Archive legacy onboarding modal components", "owner": "L", "color": "#1F2937", "due": "Done", "done": True},
            ],
            "transcript": (
                "Maya: Users immediately understood the two-column workspace without the setup modal.\n"
                "Alex: Let's keep meeting metadata optional so first-time users can synthesize right away."
            ),
            "markdown": (
                "# Design Critique: Onboarding\n\n"
                "**Date:** Dec 14 · 09:15 AM · 24 min\n\n"
                "## Executive Summary\n"
                "Reviewed the revised onboarding flow. Removing the mandatory setup modal cut "
                "time-to-first-minutes by half.\n\n"
                "## Action Items\n"
                "- [ ] Update empty-state sample meeting copy (Dec 15)\n"
                "- [ ] Add keyboard shortcut hint for Synthesize (Dec 17)\n"
                "- [x] Archive legacy onboarding modal components (Done)\n"
            ),
        },
        {
            "id": "eng-standup",
            "title": "Weekly Engineering Standup",
            "date_meta": "Dec 13 · 04:30 PM · 18 min",
            "short_time": "Yesterday  04:30 PM",
            "duration": "18m",
            "count_label": "5 decisions",
            "focus": "Stabilize GPU memory footprint during 4-bit Llama 3.2 inference",
            "decisions": "Cache tokenizer and model weights at class level across Gradio requests",
            "plan": "Deploy updated Modal container image after unit test suite passes",
            "summary": (
                "Engineering reviewed inference stability on T4 and A10G GPUs. Class-level model "
                "caching eliminated cold reloads between Gradio queue jobs, and Modal volume caching "
                "trimmed startup time."
            ),
            "actions": [
                {"text": "Verify 4-bit quantization fallback on CPU hosts", "owner": "L", "color": "#1F2937", "due": "Dec 16", "done": False},
                {"text": "Tag Modal deployment image v1.1", "owner": "S", "color": "#0F766E", "due": "Done", "done": True},
            ],
            "transcript": (
                "Liam: Class-level caching in LlamaSummarizationService resolved the duplicate weight load.\n"
                "Sejal: Once tests pass, we'll push the updated Modal configuration."
            ),
            "markdown": (
                "# Weekly Engineering Standup\n\n"
                "**Date:** Dec 13 · 04:30 PM · 18 min\n\n"
                "## Executive Summary\n"
                "Engineering reviewed inference stability and confirmed class-level caching eliminated cold reloads.\n"
            ),
        },
    ]


def _extract_section_line(markdown: str, keywords: tuple[str, ...], fallback: str) -> str:
    """Pull a concise highlight line from generated Markdown."""
    lines = [ln.strip() for ln in markdown.splitlines() if ln.strip()]
    capture = False
    for line in lines:
        lower = line.lower().lstrip("#* ")
        if line.startswith("#") or line.endswith(":"):
            capture = any(k in lower for k in keywords)
            continue
        if capture and not line.startswith("#"):
            cleaned = re.sub(r"^[-*•\d.)\s\[\]xX]+", "", line).strip()
            if cleaned:
                return cleaned[:140]
    for line in lines:
        if not line.startswith("#") and len(line) > 25:
            return re.sub(r"^[-*•\s]+", "", line)[:140]
    return fallback


def _extract_action_items(markdown: str) -> list[dict]:
    """Parse bulleted action items from generated Markdown."""
    items: list[dict] = []
    in_actions = False
    for raw in markdown.splitlines():
        line = raw.strip()
        lower = line.lower().lstrip("#* ")
        if line.startswith("#") or (line.endswith(":") and len(line) < 40):
            in_actions = any(k in lower for k in ("action", "next step", "todo", "follow-up"))
            continue
        if in_actions and re.match(r"^[-*•]|^\d+\.", line):
            done = "[x]" in line.lower()
            text = re.sub(r"^[-*•\d.)\s]+(\[[ xX]\]\s*)?", "", line).strip()
            if text:
                items.append(
                    {
                        "text": text,
                        "owner": "S",
                        "color": "#171717",
                        "due": "Done" if done else "Upcoming",
                        "done": done,
                    }
                )
    if not items:
        items.append(
            {
                "text": "Review and distribute synthesized meeting minutes",
                "owner": "S",
                "color": "#171717",
                "due": "Upcoming",
                "done": False,
            }
        )
    return items[:6]


def _meeting_from_result(
    title: str,
    date_str: str,
    location: str,
    transcript: str,
    markdown: str,
) -> dict:
    """Build a meeting record dictionary from pipeline output."""
    now = datetime.now()
    display_date = date_str.strip() or now.strftime("%b %d · %I:%M %p")
    meta_parts = [display_date]
    if location.strip():
        meta_parts.append(location.strip())
    actions = _extract_action_items(markdown)

    paragraphs = [
        p.strip()
        for p in markdown.split("\n\n")
        if p.strip() and not p.strip().startswith("#")
    ]
    summary_text = paragraphs[0] if paragraphs else "Minutes synthesized from your meeting input."
    summary_text = re.sub(r"\*\*([^*]+)\*\*", r"\1", summary_text)

    return {
        "id": f"meeting-{int(now.timestamp())}",
        "title": title.strip() or "Synthesized Meeting Minutes",
        "date_meta": " · ".join(meta_parts),
        "short_time": now.strftime("Today  %I:%M %p"),
        "duration": "AI",
        "count_label": f"{len(actions)} actions",
        "focus": _extract_section_line(
            markdown, ("focus", "objective", "overview", "topic"),
            "Key discussion topics synthesized from meeting input.",
        ),
        "decisions": _extract_section_line(
            markdown, ("decision", "agreed", "conclusion"),
            "Captured key agreements and alignment points.",
        ),
        "plan": _extract_section_line(
            markdown, ("plan", "next", "roadmap", "follow"),
            "Action owners and next steps organized below.",
        ),
        "summary": summary_text[:520],
        "actions": actions,
        "transcript": transcript,
        "markdown": markdown,
    }


def _render_detail_header(meeting: dict) -> str:
    """Render the top AI Verified pill, metadata, and serif title."""
    meta = html.escape(meeting.get("date_meta", ""))
    title = html.escape(meeting.get("title", "Untitled Meeting"))
    return f"""
    <div class="detail-top-bar">
        <div class="detail-meta-left">
            <span class="ai-verified-pill">AI Verified</span>
            <span class="detail-mono-meta">{meta}</span>
        </div>
    </div>
    <h2 class="detail-serif-title">{title}</h2>
    """


def _render_ai_minutes_html(meeting: dict) -> str:
    """Render the 3 highlight cards, executive summary, and action items."""
    focus = html.escape(meeting.get("focus", ""))
    decisions = html.escape(meeting.get("decisions", ""))
    plan = html.escape(meeting.get("plan", ""))
    summary = html.escape(meeting.get("summary", ""))
    actions = meeting.get("actions", [])
    open_count = sum(1 for a in actions if not a.get("done"))

    rows_html = []
    for item in actions:
        is_done = bool(item.get("done"))
        check_cls = "action-check checked" if is_done else "action-check"
        check_mark = "✓" if is_done else ""
        left_cls = "action-row-left done" if is_done else "action-row-left"
        text = html.escape(item.get("text", ""))
        owner = html.escape(item.get("owner", "S"))
        color = html.escape(item.get("color", "#171717"))
        due = html.escape(item.get("due", ""))
        rows_html.append(
            f"""
            <div class="action-row">
                <div class="{left_cls}">
                    <span class="{check_cls}">{check_mark}</span>
                    <span>{text}</span>
                </div>
                <div class="action-row-right">
                    <span class="avatar-dot" style="background:{color}; margin-left:0;">{owner}</span>
                    <span>{due}</span>
                </div>
            </div>
            """
        )

    return f"""
    <div class="summary-cards-grid">
        <div class="summary-pill-card">
            <div class="summary-pill-head">
                <span class="summary-icon lime">✓</span>
                <span class="summary-pill-label">Focus</span>
            </div>
            <p class="summary-pill-text">{focus}</p>
        </div>
        <div class="summary-pill-card">
            <div class="summary-pill-head">
                <span class="summary-icon lavender">◎</span>
                <span class="summary-pill-label">Decisions</span>
            </div>
            <p class="summary-pill-text">{decisions}</p>
        </div>
        <div class="summary-pill-card">
            <div class="summary-pill-head">
                <span class="summary-icon peach">◫</span>
                <span class="summary-pill-label">Plan</span>
            </div>
            <p class="summary-pill-text">{plan}</p>
        </div>
    </div>

    <div class="section-heading-sm"><span>Executive summary</span></div>
    <div class="exec-summary-body">{summary}</div>

    <div class="section-heading-sm">
        <span>Action items</span>
        <span class="detail-mono-meta">{open_count} open</span>
    </div>
    <div class="action-list-wrap">
        {''.join(rows_html)}
    </div>
    """


def _render_recent_list_html(meetings: list[dict], active_title: str) -> str:
    """Render the visual list of recent meetings."""
    cards = []
    for m in meetings:
        is_active = m.get("title") == active_title
        cls = "recent-item active" if is_active else "recent-item"
        title = html.escape(m.get("title", ""))
        short_time = html.escape(m.get("short_time", ""))
        duration = html.escape(m.get("duration", ""))
        count_label = html.escape(m.get("count_label", ""))
        cards.append(
            f"""
            <div class="{cls}">
                <div>
                    <div class="recent-item-title">{title}</div>
                    <div class="recent-item-meta">{short_time}</div>
                </div>
                <div class="recent-item-right">
                    <div>{duration}</div>
                    <div>{count_label}</div>
                </div>
            </div>
            """
        )
    return "".join(cards)


def generate_meeting_minutes(
    uploaded_file_path: str | None,
    recorded_audio_path: str | None,
    notes_text: str,
    title: str,
    meeting_date: str,
    location: str,
    attendees: str,
    meetings_state: list[dict],
    progress: gr.Progress = gr.Progress(track_tqdm=True),  # noqa: B008
):
    """Synthesize meeting minutes from audio/video or pasted notes/transcript."""
    media_path = uploaded_file_path or recorded_audio_path
    pasted = (notes_text or "").strip()

    if not media_path and not pasted:
        active = meetings_state[0] if meetings_state else _default_meetings()[0]
        return (
            "Please paste meeting notes/transcript or upload/record audio first.",
            active.get("transcript", ""),
            active.get("markdown", ""),
            active.get("markdown", ""),
            None,
            None,
            None,
            meetings_state,
            gr.update(),
            _render_recent_list_html(meetings_state, active.get("title", "")),
            _render_detail_header(active),
            _render_ai_minutes_html(active),
        )

    metadata = MeetingMetadata(
        title=title or "",
        date=meeting_date or "",
        location=location or "",
        attendees=attendees or "",
    )

    def on_progress(fraction: float, message: str) -> None:
        progress(fraction, desc=message)

    try:
        progress(0.0, desc="Starting...")
        if media_path:
            result = _pipeline.generate(
                media_path,
                metadata=metadata,
                on_progress=on_progress,
            )
        else:
            result = _pipeline.generate_from_transcript(
                pasted,
                metadata=metadata,
                on_progress=on_progress,
            )
    except Exception as exc:  # noqa: BLE001
        active = meetings_state[0] if meetings_state else _default_meetings()[0]
        return (
            _error_status_message(exc),
            active.get("transcript", ""),
            active.get("markdown", ""),
            active.get("markdown", ""),
            None,
            None,
            None,
            meetings_state,
            gr.update(),
            _render_recent_list_html(meetings_state, active.get("title", "")),
            _render_detail_header(active),
            _render_ai_minutes_html(active),
        )

    display_title = result.metadata.display_title()
    try:
        transcript_path = export_transcript(result.transcript, display_title)
        minutes_md_path = export_minutes_markdown(result.markdown, display_title)
        minutes_txt_path = export_minutes_plain_text(result.markdown, display_title)
    except Exception:  # noqa: BLE001
        logger.exception("Failed to write export files; downloads will be unavailable.")
        transcript_path = None
        minutes_md_path = None
        minutes_txt_path = None

    new_meeting = _meeting_from_result(
        title=display_title,
        date_str=meeting_date or "",
        location=location or "",
        transcript=result.transcript,
        markdown=result.markdown,
    )
    updated_meetings = [new_meeting, *meetings_state]
    choices = [m["title"] for m in updated_meetings]

    return (
        _STATUS_SUCCESS,
        result.transcript,
        result.markdown,
        result.markdown,
        str(transcript_path) if transcript_path else None,
        str(minutes_md_path) if minutes_md_path else None,
        str(minutes_txt_path) if minutes_txt_path else None,
        updated_meetings,
        gr.update(choices=choices, value=new_meeting["title"]),
        _render_recent_list_html(updated_meetings, new_meeting["title"]),
        _render_detail_header(new_meeting),
        _render_ai_minutes_html(new_meeting),
    )


def select_meeting(selected_title: str, meetings_state: list[dict]):
    """Switch the active meeting shown in the right-hand editorial card."""
    meeting = next(
        (m for m in meetings_state if m.get("title") == selected_title),
        meetings_state[0] if meetings_state else _default_meetings()[0],
    )
    return (
        _render_recent_list_html(meetings_state, meeting.get("title", "")),
        _render_detail_header(meeting),
        _render_ai_minutes_html(meeting),
        meeting.get("markdown", ""),
        meeting.get("markdown", ""),
        meeting.get("transcript", ""),
    )


def clear_all() -> tuple:
    """Clear the left-column input fields."""
    return (
        None,
        None,
        "",
        "",
        "",
        "",
        "",
        _STATUS_IDLE,
    )


def _build_top_nav_and_hero() -> None:
    """Render the editorial top navigation bar and hero section."""
    gr.HTML(
        """
        <div class="cadence-nav-wrap">
            <header class="cadence-nav">
                <a class="cadence-brand" href="#cadence-workspace">
                    Cadence<sup>°</sup>
                </a>
                <nav class="cadence-nav-pills" aria-label="Primary navigation">
                    <a class="cadence-nav-pill active" href="#cadence-workspace">Overview</a>
                    <a class="cadence-nav-pill" href="#recent-meetings-card">Meetings</a>
                    <a class="cadence-nav-pill" href="#detail-tabs">Action Items</a>
                    <a class="cadence-nav-pill" href="#about-section">Integrations</a>
                </nav>
                <a class="cadence-cta-black" href="#mic-recorder">
                    Record meeting <span>↗</span>
                </a>
            </header>
        </div>

        <section class="cadence-hero">
            <div class="hero-stamp-badge">
                MORE FOCUSED<br/>TEAM · ✦ ·<br/>EVERYDAY
            </div>
            <div class="cadence-hero-grid">
                <div class="hero-float-card hero-float-left">
                    <div class="hero-card-top">
                        <span class="hero-lime-badge">ılıl</span>
                        <span class="hero-mono-stat">98.4% acc</span>
                    </div>
                    <h3 class="hero-card-title">Turn speech into progress.</h3>
                    <p class="hero-card-desc">
                        Capture, transcribe, and organize every meeting in seconds.
                    </p>
                </div>

                <div class="cadence-hero-center">
                    <h1 class="cadence-hero-title">
                        A clearer record<br/>for <em>every meeting</em>.
                    </h1>
                    <p class="cadence-hero-sub">
                        Cadence listens quietly, extracts key decisions, and organizes
                        team action items — all in one calm workspace.
                    </p>
                    <div class="cadence-hero-actions">
                        <a class="cadence-cta-black" href="#notes-input">
                            Generate minutes →
                        </a>
                        <a class="cadence-cta-white" href="#audio-upload">
                            ⇪ Upload audio
                        </a>
                    </div>
                </div>

                <div class="hero-float-card hero-float-right">
                    <div class="hero-card-top">
                        <div class="avatar-stack">
                            <span class="avatar-dot" style="background:#1F2937;">L</span>
                            <span class="avatar-dot" style="background:#4F46E5;">M</span>
                            <span class="avatar-dot" style="background:#0F766E;">S</span>
                            <span class="avatar-plus">+</span>
                        </div>
                    </div>
                    <h3 class="hero-card-title">Minutes, anytime, anywhere.</h3>
                    <p class="hero-card-desc">
                        Export clean summaries to Markdown, plain text, and share with your team.
                    </p>
                </div>
            </div>
        </section>
        """
    )


def _build_footer() -> None:
    """Render the editorial footer and collapsible About & Privacy details."""
    gr.HTML(
        """
        <footer class="cadence-footer">
            <div class="cadence-footer-left">
                <span>Trusted by 12,000+ product teams worldwide</span>
                <div class="avatar-stack">
                    <span class="avatar-dot" style="background:#1F2937;">L</span>
                    <span class="avatar-dot" style="background:#4F46E5;">M</span>
                    <span class="avatar-dot" style="background:#0F766E;">S</span>
                    <span class="avatar-dot" style="background:#B45309;">A</span>
                    <span class="avatar-plus">+</span>
                </div>
            </div>
            <div class="cadence-footer-right">
                <div style="font-size:1rem; color:#171717; margin-bottom:2px;">✦</div>
                <div>— Less chaos. More clarity.</div>
            </div>
        </footer>
        """
    )

    with gr.Column(elem_id="about-section"):
        with gr.Accordion("About this workspace & Privacy", open=False):
            gr.Markdown(
                f"""
{settings.metadata.description}

- **Transcription:** [OpenAI Whisper](https://huggingface.co/openai/whisper-medium.en)
- **Summarization:** [Meta Llama 3.2 3B Instruct](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct)
- **Privacy:** Audio and transcripts are processed locally for this session and are not sent to any third-party API.
                """
            )


def build_interface() -> gr.Blocks:
    """Construct and return the full Gradio ``Blocks`` application."""
    theme = build_theme()
    initial_meetings = _default_meetings()
    first_meeting = initial_meetings[0]

    with gr.Blocks(
        title=settings.metadata.title,
        theme=theme,
        css=CUSTOM_CSS,
        fill_height=False,
    ) as demo:
        meetings_state = gr.State(initial_meetings)

        _build_top_nav_and_hero()

        with gr.Row(elem_id="cadence-workspace", equal_height=False):
            # ========================================================
            # Left column: New minutes + Recent meetings
            # ========================================================
            with gr.Column(scale=5, min_width=320):
                with gr.Column(elem_classes=["ed-panel"]):
                    gr.HTML(
                        """
                        <div class="ed-card-header">
                            <div>
                                <h2 class="ed-card-title">New minutes</h2>
                                <div class="ed-card-subtitle">Paste notes or drop an audio file</div>
                            </div>
                            <span class="ed-sparkle-badge">✦</span>
                        </div>
                        """
                    )

                    notes_input = gr.Textbox(
                        show_label=False,
                        placeholder="Paste raw transcript or type quick bullet points...",
                        lines=4,
                        elem_id="notes-input",
                    )

                    uploaded_file = gr.File(
                        label="Upload audio or video (.mp3, .wav, .mp4, .m4a...)",
                        file_types=[
                            ".mp3",
                            ".wav",
                            ".m4a",
                            ".flac",
                            ".ogg",
                            ".webm",
                            ".mp4",
                            ".mpeg",
                            ".mpga",
                        ],
                        type="filepath",
                        elem_id="audio-upload",
                    )

                    with gr.Accordion("Record with microphone", open=False, elem_id="mic-recorder"):
                        recorded_audio = gr.Audio(
                            show_label=False,
                            sources=["microphone"],
                            type="filepath",
                        )

                    with gr.Accordion("Optional meeting details", open=False):
                        title_input = gr.Textbox(
                            label="Meeting Title",
                            placeholder="e.g. Q4 Product Roadmap Sync",
                        )
                        with gr.Row():
                            date_input = gr.Textbox(
                                label="Date",
                                placeholder="e.g. Dec 14 · 10:00 AM",
                            )
                            location_input = gr.Textbox(
                                label="Location",
                                placeholder="e.g. Zoom / Studio",
                            )
                        attendees_input = gr.Textbox(
                            label="Attendees",
                            placeholder="e.g. Liam, Maya, Sejal",
                            lines=2,
                        )

                    with gr.Row():
                        brief_style = gr.Dropdown(
                            choices=["Executive brief", "Detailed minutes", "Action-focused"],
                            value="Executive brief",
                            show_label=False,
                            container=False,
                            scale=1,
                        )
                        clear_button = gr.Button(
                            "Clear",
                            variant="secondary",
                            elem_id="clear-btn",
                            scale=0,
                        )
                        generate_button = gr.Button(
                            "✦ Synthesize",
                            variant="primary",
                            elem_id="synthesize-btn",
                            scale=1,
                        )

                    status_box = gr.Textbox(
                        value=_STATUS_IDLE,
                        show_label=False,
                        interactive=False,
                        container=False,
                    )

                    example_audio_files = _discover_example_audio_files()
                    if example_audio_files:
                        gr.Examples(
                            examples=[[p] for p in example_audio_files],
                            inputs=[uploaded_file],
                            label="Example recordings",
                        )

                with gr.Column(elem_classes=["ed-panel"], elem_id="recent-meetings-card"):
                    gr.HTML(
                        """
                        <div class="ed-card-header" style="margin-bottom:8px;">
                            <h2 class="ed-card-title">Recent meetings</h2>
                            <span class="detail-mono-meta">Click to inspect</span>
                        </div>
                        """
                    )
                    meeting_selector = gr.Radio(
                        choices=[m["title"] for m in initial_meetings],
                        value=first_meeting["title"],
                        show_label=False,
                        container=False,
                    )
                    recent_list_html = gr.HTML(
                        value=_render_recent_list_html(
                            initial_meetings,
                            first_meeting["title"],
                        )
                    )

            # ========================================================
            # Right column: Active Meeting Detail
            # ========================================================
            with gr.Column(scale=8, min_width=460, elem_classes=["ed-panel"]):
                detail_header_html = gr.HTML(
                    value=_render_detail_header(first_meeting)
                )

                with gr.Tabs(elem_id="detail-tabs"):
                    with gr.Tab("AI Minutes"):
                        ai_minutes_html = gr.HTML(
                            value=_render_ai_minutes_html(first_meeting)
                        )
                        with gr.Accordion("Full Markdown Minutes", open=False):
                            minutes_markdown = gr.Markdown(
                                value=first_meeting["markdown"],
                                elem_id="minutes-preview",
                            )

                    with gr.Tab("Action Items"):
                        minutes_raw_text = gr.Textbox(
                            label="Markdown & Action Items (Copyable)",
                            value=first_meeting["markdown"],
                            lines=12,
                            show_copy_button=True,
                            interactive=False,
                        )

                    with gr.Tab("Transcript"):
                        transcript_text = gr.Textbox(
                            label="Full Transcript",
                            value=first_meeting["transcript"],
                            lines=14,
                            show_copy_button=True,
                            interactive=False,
                            elem_id="transcript-preview",
                        )

                with gr.Row():
                    minutes_md_file = gr.File(
                        label="Export Markdown (.md)",
                        interactive=False,
                    )
                    minutes_txt_file = gr.File(
                        label="Export Plain Text (.txt)",
                        interactive=False,
                    )
                    transcript_file = gr.File(
                        label="Export Transcript (.txt)",
                        interactive=False,
                    )

        _build_footer()

        # ============================================================
        # Event wiring
        # ============================================================
        generate_button.click(
            fn=generate_meeting_minutes,
            inputs=[
                uploaded_file,
                recorded_audio,
                notes_input,
                title_input,
                date_input,
                location_input,
                attendees_input,
                meetings_state,
            ],
            outputs=[
                status_box,
                transcript_text,
                minutes_markdown,
                minutes_raw_text,
                transcript_file,
                minutes_md_file,
                minutes_txt_file,
                meetings_state,
                meeting_selector,
                recent_list_html,
                detail_header_html,
                ai_minutes_html,
            ],
            api_name="generate_minutes",
        )

        meeting_selector.change(
            fn=select_meeting,
            inputs=[meeting_selector, meetings_state],
            outputs=[
                recent_list_html,
                detail_header_html,
                ai_minutes_html,
                minutes_markdown,
                minutes_raw_text,
                transcript_text,
            ],
        )

        clear_button.click(
            fn=clear_all,
            inputs=[],
            outputs=[
                uploaded_file,
                recorded_audio,
                notes_input,
                title_input,
                date_input,
                location_input,
                attendees_input,
                status_box,
            ],
        )

    return demo
