import re
import pandas as pd


def preprocess(data):
    # 24-hour aur 12-hour (AM/PM) dono WhatsApp date formats handle karta hai
    pattern = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}(?:\s?[apAP][mM])?\s-\s'

    messages = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    # Extra spaces aur ' - ' hatayein
    clean_dates = [d.replace(' - ', '').strip() for d in dates]

    df = pd.DataFrame({'user_message': messages, 'message_date': clean_dates})

    # Date parsing (24-hr ya 12-hr automatic detection)
    try:
        df['message_date'] = pd.to_datetime(df['message_date'], format='%d/%m/%y, %H:%M')
    except ValueError:
        try:
            df['message_date'] = pd.to_datetime(df['message_date'], format='%d/%m/%Y, %H:%M')
        except ValueError:
            df['message_date'] = pd.to_datetime(df['message_date'], dayfirst=True, errors='coerce')

    df.dropna(subset=['message_date'], inplace=True)
    df.rename(columns={'message_date': 'date'}, inplace=True)

    # User aur Message split karein
    users = []
    clean_messages = []
    for message in df['user_message']:
        entry = re.split(r'([\w\W]+?):\s', message, maxsplit=1)
        if entry[1:]:
            users.append(entry[1])
            clean_messages.append(entry[2])
        else:
            users.append('group_notification')
            clean_messages.append(entry[0])

    df['user'] = users
    df['message'] = clean_messages
    df.drop(columns=['user_message'], inplace=True)

    # Time-based columns extract karein
    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    period = []
    for hour in df['hour']:
        if hour == 23:
            period.append("23-00")
        elif hour == 0:
            period.append("00-1")
        else:
            period.append(f"{hour}-{hour + 1}")

    df['period'] = period
    return df