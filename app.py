import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta

# Constants
DATA_FILE = 'schedule_data.json'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
START_HOUR = 8
END_HOUR = 20  # 8 PM
TIME_SLOTS = [f"{h:02d}:00" for h in range(START_HOUR, END_HOUR + 1)] + \
             [f"{h:02d}:30" for h in range(START_HOUR, END_HOUR)]
TIME_SLOTS = sorted(list(set(TIME_SLOTS))) # Ensure sorted and unique

st.set_page_config(page_title="Team Meeting Scheduler", layout="wide")

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f)

def main():
    st.title("📅 Team Meeting Scheduler")
    st.markdown("Find the perfect time to meet on campus!")

    # Load data
    data = load_data()

    # Sidebar: User Identity
    with st.sidebar:
        st.header("Who are you?")
        username = st.text_input("Enter your name").strip()
        
        if username:
             if username not in data:
                data[username] = {day: [] for day in DAYS}
        
    if not username:
        st.info("👈 Please enter your name in the sidebar to start.")
        
        # Public View (Aggregate) - Show schedule even if not logged in
        if data:
            st.header("Team Availability Overview")
            # Create aggregate dataframe
            schedule_grid = pd.DataFrame(0, index=TIME_SLOTS, columns=DAYS)

            for user_name, user_schedule in data.items():
                for day, slots in user_schedule.items():
                    for slot in slots:
                        if slot in TIME_SLOTS:
                            schedule_grid.loc[slot, day] += 1
            
            # Heatmap Visualization
            st.subheader("Availability Heatmap")
            st.dataframe(
                schedule_grid.style.background_gradient(cmap="Greens", axis=None).format("{:.0f}"),
                use_container_width=True,
                height=600
            )
        else:
             st.write("No data available yet.")
        
        # Sidebar participants list (for anonymous view)
        with st.sidebar:
            st.divider()
            st.subheader("Participants")
            for user in data:
                st.write(f"👤 {user}")
        return

    # User Input Section
    st.header(f"Update Availability for {username}")

    # Tabs for Input and View
    tab1, tab2 = st.tabs(["My Availability", "Team Schedule"])

    with tab1:
        st.write("Select the times you are available for each day:")
        
        with st.form("availability_form"):
            new_schedule = {}
            cols = st.columns(len(DAYS))
            
            for i, day in enumerate(DAYS):
                with cols[i]:
                    st.subheader(day)
                    current_slots = data[username].get(day, [])
                    # Ensure current_slots are valid
                    valid_defaults = [s for s in current_slots if s in TIME_SLOTS]
                    
                    selected_slots = st.multiselect(
                        "Times",
                        options=TIME_SLOTS,
                        default=valid_defaults,
                        key=f"{username}_{day}",
                        label_visibility="collapsed"
                    )
                    new_schedule[day] = selected_slots
            
            st.markdown("---")
            submitted = st.form_submit_button("Save Availability", type="primary")
            if submitted:
                data[username] = new_schedule
                save_data(data)
                st.success("Availability saved!")
                st.rerun()

    with tab2:
        st.header("Team Availability Overview")
        if not data:
            st.write("No data available yet.")
        else:
            # Create aggregate dataframe
            # 0 = No one, 1 = One person, etc.
            schedule_grid = pd.DataFrame(0, index=TIME_SLOTS, columns=DAYS)

            for user_name, user_schedule in data.items():
                for day, slots in user_schedule.items():
                    for slot in slots:
                        if slot in TIME_SLOTS:
                            schedule_grid.loc[slot, day] += 1
            
            # Display best times first
            max_attendees = schedule_grid.max().max()
            if max_attendees > 0:
                st.success(f"🎉 Best Meeting Times ({int(max_attendees)} people available)")
                best_times = []
                for day in DAYS:
                    best_slots = schedule_grid[schedule_grid[day] == max_attendees].index.tolist()
                    if best_slots:
                        st.subheader(day)
                        st.write(", ".join(best_slots))
            else:
                st.info("No common times found yet.")

            st.divider()
            
            # Heatmap Visualization
            st.subheader("Availability Heatmap")
            st.write("Darker cells = More people available")
            
            # Style the dataframe
            st.dataframe(
                schedule_grid.style.background_gradient(cmap="Greens", axis=None).format("{:.0f}"),
                use_container_width=True,
                height=600
            )

    # Sidebar Data Management
    with st.sidebar:
        st.divider()
        st.subheader("Participants")
        for user in data:
            st.write(f"👤 {user}")
        
        st.divider()
        with st.expander("How to share?"):
            st.write("To send a link to your team:")
            st.write("1. Push this code to GitHub.")
            st.write("2. Sign up for [Streamlit Cloud](https://streamlit.io/cloud).")
            st.write("3. Deploy the app from your repo.")
            st.write("4. Share the generated URL!")


if __name__ == "__main__":
    main()
