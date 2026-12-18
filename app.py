import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import preprocessor
import helper

st.set_page_config(page_title="WhatsApp Chat Analyzer", layout="wide")
st.sidebar.title("WhatsApp Chat Analyzer")

uploaded_file = st.sidebar.file_uploader("Upload Exported WhatsApp Chat (.txt)", type=["txt"])

if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8", errors="ignore")
    df = preprocessor.preprocess(data)

    # User selection dropdown
    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Analyze Chat For:", user_list)

    if st.sidebar.button("Show Analysis"):
        # 1. Top KPI Metrics
        num_messages, words, num_media, num_links = helper.fetch_stats(selected_user, df)
        st.title(f"Chat Analytics Overview — {selected_user}")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Messages", num_messages)
        col2.metric("Total Words", words)
        col3.metric("Media Shared", num_media)
        col4.metric("Links Shared", num_links)

        st.markdown("---")

        # 2. Monthly & Daily Timelines
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Monthly Timeline")
            timeline = helper.monthly_timeline(selected_user, df)
            fig, ax = plt.subplots()
            ax.plot(timeline['time'], timeline['message'], color='#25D366', marker='o')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        with col2:
            st.subheader("Daily Timeline")
            daily = helper.daily_timeline(selected_user, df)
            fig, ax = plt.subplots()
            ax.plot(daily['only_date'], daily['message'], color='#128C7E')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        # 3. Activity Map (Day & Month)
        st.subheader("Activity Map")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Most Busy Day**")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_day.index, busy_day.values, color='#075E54')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        with col2:
            st.markdown("**Most Busy Month**")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_month.index, busy_month.values, color='#34B7F1')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        # 4. Weekly Activity Heatmap
        st.subheader("Weekly Activity Heatmap")
        user_heatmap = helper.activity_heatmap(selected_user, df)
        if not user_heatmap.empty:
            fig, ax = plt.subplots(figsize=(14, 5))
            sns.heatmap(user_heatmap, cmap="YlGnBu", ax=ax)
            st.pyplot(fig)

        # 5. Most Busy Users (Only for Overall)
        if selected_user == 'Overall':
            st.subheader("Most Active Users")
            x, new_df = helper.most_busy_users(df)
            col1, col2 = st.columns(2)
            with col1:
                fig, ax = plt.subplots()
                ax.bar(x.index, x.values, color='#FF6B6B')
                plt.xticks(rotation='vertical')
                st.pyplot(fig)
            with col2:
                st.dataframe(new_df, use_container_width=True)

        # 6. Most Common Words & Emojis
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Most Common Words")
            common_df = helper.most_common_words(selected_user, df)
            if not common_df.empty:
                fig, ax = plt.subplots()
                ax.barh(common_df['Word'], common_df['Count'], color='#4ECDC4')
                ax.invert_yaxis()
                st.pyplot(fig)

        with col2:
            st.subheader("Top Emojis Used")
            emoji_df = helper.emoji_helper(selected_user, df)
            if not emoji_df.empty:
                st.dataframe(emoji_df, use_container_width=True)
            else:
                st.info("No emojis found in selected messages.")
else:
    st.info("Left sidebar se apni WhatsApp exported `.txt` file upload karein (Export Chat -> Without Media).")