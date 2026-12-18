from urlextract import URLExtract
from collections import Counter
import pandas as pd
import emoji

extract = URLExtract()

STOP_WORDS = {
    'hai', 'hain', 'ho', 'hu', 'hun', 'ka', 'ki', 'ke', 'ko', 'se', 'me', 'mein',
    'par', 'pe', 'aur', 'ya', 'to', 'toh', 'bhi', 'hi', 'nahi', 'nhi', 'na', 'kya',
    'kyu', 'kyon', 'kaise', 'kab', 'kahan', 'ye', 'yeh', 'wo', 'woh', 'is', 'us',
    'in', 'un', 'jo', 'jab', 'tab', 'ab', 'abhi', 'sir', 'mam', 'ok', 'okay', 'hn',
    'haan', 'ji', 'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can',
    'her', 'was', 'one', 'our', 'out', 'with', 'this', 'that', 'from', 'have', 'will',
    'your', 'more', 'please', 'kindly', 'message', 'deleted', 'omitted', 'media'
}


def fetch_stats(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    num_messages = df.shape[0]

    words = []
    for message in df['message']:
        words.extend(message.split())

    num_media_messages = df[df['message'].str.contains('<Media omitted>', na=False)].shape[0]

    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))

    return num_messages, len(words), num_media_messages, len(links)


def most_busy_users(df):
    df_clean = df[df['user'] != 'group_notification']
    x = df_clean['user'].value_counts().head()
    percent_df = (
        round((df_clean['user'].value_counts() / df_clean.shape[0]) * 100, 2)
        .reset_index()
    )
    percent_df.columns = ['User', 'Percentage (%)']
    return x, percent_df


def most_common_words(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[~temp['message'].str.contains('<Media omitted>|This message was deleted', na=False)]

    words = []
    for message in temp['message']:
        for word in message.lower().split():
            clean_word = ''.join(ch for ch in word if ch.isalnum())
            if clean_word and clean_word not in STOP_WORDS and not clean_word.isdigit():
                words.append(clean_word)

    return pd.DataFrame(Counter(words).most_common(15), columns=['Word', 'Count'])


def emoji_helper(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        emojis.extend([c for c in message if c in emoji.EMOJI_DATA])

    return pd.DataFrame(Counter(emojis).most_common(10), columns=['Emoji', 'Count'])


def monthly_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    timeline['time'] = timeline['month'] + '-' + timeline['year'].astype(str)
    return timeline


def daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df.groupby('only_date').count()['message'].reset_index()


def week_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()


def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()


def activity_heatmap(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(
        index='day_name', columns='period', values='message', aggfunc='count'
    ).fillna(0)
    return user_heatmap