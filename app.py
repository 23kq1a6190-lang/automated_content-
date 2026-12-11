import os
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from agent import generate_content
from database import (
    init_db, save_content, list_content, get_content,
    create_schedule, list_schedules, update_schedule_status,
    save_analytics, analytics_summary, list_analytics
)
from media import create_cover_image, create_voiceover
from scheduler import start_scheduler

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")
(BASE_DIR / "media").mkdir(exist_ok=True)

st.set_page_config(page_title="Automated Content Creation Agent", page_icon="🤖", layout="wide")
init_db()
start_scheduler()

st.title("🤖 Automated Content Creation and Scheduling Agent")
st.caption("Generate content, prepare media, schedule posts, and monitor engagement.")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Choose a section", ["Dashboard", "Create Content", "Schedule Posts", "Media Studio", "Analytics"])
    st.divider()
    st.caption("Automatic publishing is simulated until you configure approved social-platform API credentials.")

if page == "Dashboard":
    contents = list_content()
    schedules = list_schedules()
    metrics = analytics_summary()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Content drafts", len(contents))
    c2.metric("Scheduled posts", sum(x["status"] == "Scheduled" for x in schedules))
    c3.metric("Published", sum(x["status"] == "Published" for x in schedules))
    c4.metric("Total views", metrics["views"])
    st.subheader("Recent content")
    if contents:
        st.dataframe(pd.DataFrame(contents).head(10), use_container_width=True, hide_index=True)
    else:
        st.info("No drafts yet. Open Create Content to generate your first post.")
    st.subheader("Upcoming posts")
    upcoming = [x for x in schedules if x["status"] == "Scheduled"]
    if upcoming:
        st.dataframe(pd.DataFrame(upcoming), use_container_width=True, hide_index=True)
    else:
        st.info("No upcoming posts. Create a draft and schedule it.")

elif page == "Create Content":
    st.subheader("Create a new content package")
    with st.form("create_form"):
        topic = st.text_input("Topic", "How to Cook Chicken Biryani")
        keywords = st.text_input("Keywords", "chicken, biryani, rice, Indian food, recipe")
        platform = st.selectbox("Target platform", ["Instagram", "Facebook", "LinkedIn", "X", "YouTube"])
        tone = st.selectbox("Tone", ["Friendly", "Professional", "Educational", "Creative"])
        language = st.selectbox("Language", ["English", "Telugu", "Hindi"])
        submitted = st.form_submit_button("✨ Generate content", type="primary")
    if submitted:
        if not topic.strip():
            st.error("Please enter a topic.")
        else:
            with st.spinner("AI is preparing your content package..."):
                try:
                    result = generate_content(topic.strip(), keywords.strip(), platform, tone, language)
                    st.session_state["draft_result"] = result
                except Exception as e:
                    st.error(f"Content generation failed: {e}")
    result = st.session_state.get("draft_result")
    if result:
        st.markdown("### Review generated content")
        st.text_area("Title", result["title"], key="draft_title")
        st.text_area("Caption / description", result["caption"], height=220, key="draft_caption")
        st.text_area("Ingredients / key points", result["body"], height=220, key="draft_body")
        st.text_area("Hashtags", result["hashtags"], key="draft_hashtags")
        st.text_area("Image-generation prompt", result["image_prompt"], height=100, key="draft_image_prompt")
        st.text_area("Video storyboard", result["video_script"], height=140, key="draft_video_script")
        st.text_area("Voice-over script", result["voice_script"], height=140, key="draft_voice_script")
        if st.button("💾 Save content draft", type="primary"):
            content_id = save_content(
                topic=topic if "topic" in locals() else result["title"],
                platform=result["platform"],
                title=st.session_state["draft_title"],
                caption=st.session_state["draft_caption"],
                body=st.session_state["draft_body"],
                hashtags=st.session_state["draft_hashtags"],
                image_prompt=st.session_state["draft_image_prompt"],
                video_script=st.session_state["draft_video_script"],
                voice_script=st.session_state["draft_voice_script"],
            )
            st.success(f"Draft saved. Content ID: {content_id}")
            st.session_state["saved_content_id"] = content_id

elif page == "Schedule Posts":
    st.subheader("Schedule a saved draft")
    contents = list_content()
    if not contents:
        st.info("Create and save a draft first.")
    else:
        labels = {f'#{x["content_id"]} — {x["title"]} ({x["platform"]})': x["content_id"] for x in contents}
        with st.form("schedule_form"):
            selected = st.selectbox("Choose draft", list(labels.keys()))
            target_date = st.date_input("Publish date", min_value=date.today())
            target_time = st.time_input("Publish time", value=(datetime.now() + timedelta(minutes=5)).time().replace(second=0, microsecond=0))
            mode = st.selectbox("Publishing mode", ["Simulation (safe demo)", "Real API (requires integration)"])
            submit_schedule = st.form_submit_button("Add to schedule", type="primary")
        if submit_schedule:
            scheduled_at = datetime.combine(target_date, target_time)
            if scheduled_at <= datetime.now():
                st.error("Choose a future date and time.")
            elif mode.startswith("Real"):
                st.warning("Real publishing is not enabled in this starter project. Configure and test the official platform adapter before selecting real publishing.")
            else:
                create_schedule(labels[selected], scheduled_at.isoformat(timespec="seconds"), "simulation")
                st.success("Post scheduled. Keep this Streamlit app running for the in-app scheduler to process it.")
                st.rerun()
    st.subheader("Schedule list")
    schedules = list_schedules()
    if schedules:
        st.dataframe(pd.DataFrame(schedules), use_container_width=True, hide_index=True)
        st.caption("The scheduler checks due posts while this app is running. Simulation changes the status; it does not publish to a social network.")
        choices = {f'Post #{x["post_id"]} — {x["title"]} ({x["status"]})': x["post_id"] for x in schedules}
        selected_post = st.selectbox("Select a post to update", list(choices.keys()))
        new_status = st.selectbox("Set status", ["Scheduled", "Published", "Cancelled"])
        if st.button("Update status"):
            update_schedule_status(choices[selected_post], new_status)
            st.success("Status updated.")
            st.rerun()
    else:
        st.info("No scheduled posts yet.")

elif page == "Media Studio":
    st.subheader("Prepare media for your content")
    contents = list_content()
    if not contents:
        st.info("Save a content draft first.")
    else:
        options = {f'#{x["content_id"]} — {x["title"]}': x["content_id"] for x in contents}
        selected_id = st.selectbox("Choose content", list(options.keys()))
        item = get_content(options[selected_id])
        st.write("**Image prompt**")
        st.write(item["image_prompt"])
        st.write("**Video storyboard**")
        st.write(item["video_script"])
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Create branded cover image"):
                path = create_cover_image(item["title"], item["caption"])
                st.image(str(path), caption="Generated cover graphic")
                st.success(f"Saved to {path}")
        with col2:
            if st.button("Create voice-over audio"):
                try:
                    path = create_voiceover(item["voice_script"], item["content_id"])
                    st.audio(str(path))
                    st.success(f"Saved to {path}")
                except Exception as e:
                    st.error(f"Voice-over creation failed: {e}")
        st.info("This starter creates a local graphic and text-to-speech voice-over. The AI image prompt and storyboard can be used with a dedicated image/video generation service.")

elif page == "Analytics":
    st.subheader("Content performance")
    summary = analytics_summary()
    a, b, c, d = st.columns(4)
    a.metric("Views", summary["views"])
    b.metric("Likes", summary["likes"])
    c.metric("Comments", summary["comments"])
    d.metric("Shares", summary["shares"])
    schedules = list_schedules()
    if schedules:
        options = {f'Post #{x["post_id"]} — {x["title"]}': x["post_id"] for x in schedules}
        with st.form("analytics_form"):
            selected = st.selectbox("Post", list(options.keys()))
            views = st.number_input("Views", min_value=0, step=1)
            likes = st.number_input("Likes", min_value=0, step=1)
            comments = st.number_input("Comments", min_value=0, step=1)
            shares = st.number_input("Shares", min_value=0, step=1)
            save = st.form_submit_button("Save engagement metrics")
        if save:
            save_analytics(options[selected], int(views), int(likes), int(comments), int(shares))
            st.success("Metrics saved.")
            st.rerun()
    else:
        st.info("Schedule a post before recording metrics.")
    rows = list_analytics()
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
