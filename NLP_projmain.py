import tkinter as tk    # for GUI creation
from tkinter import ttk, scrolledtext, messagebox   # for GUI messages
from googleapiclient.discovery import build    # using API library
import nltk      # natural language toolkit
from nltk.sentiment.vader import SentimentIntensityAnalyzer  # vader - model ; SIA - package for sentiment analysis
import re  # regular expression for patterns

# Download vader_lexicon
nltk.download("vader_lexicon")   # sentiment analysis tool

# Initialize sentiment analyzer
sia = SentimentIntensityAnalyzer()

# YouTube API key
API_KEY = "AIzaSyA_BcBUn7tbDh2-WJf1LsrdanCWnwT_z6g"


# extract video ID from a full YouTube URL
def extract_video_id(url):
    match = re.search(r"v=([^&]+)", url)    # searches the string from v= and gets all characters until & in the url
    return match.group(1) if match else None       # group(1) - gets the id group

# fetch comments using YouTube API
def get_youtube_comments(video_id, max_comments=100):            # give video_id and get 100 comments initially
    youtube = build("youtube", "v3", developerKey=API_KEY)   # initializes the YouTube API client using API key.
    comments = []      # list to store comments
    next_page_token = None   # get the next set of comments (pagination).

    while len(comments) < max_comments:
        request = youtube.commentThreads().list(     # builds the API request
            part="snippet",            # to get comment details
            videoId=video_id,          # get the video id
            textFormat="plainText",    # get text
            maxResults=100,            # get upto 100 comments
            pageToken=next_page_token  # for loading next set
        )
        response = request.execute()   # Sends the request to YouTube and receives the result.

        for item in response["items"]:    # list where each item contains data for one comment.
            comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]    # path for fetching comments
            comments.append(comment)
            if len(comments) >= max_comments:
                break

        next_page_token = response.get("nextPageToken")  # continue the loop with the new token
        if not next_page_token:
            break

    return comments

# analyze sentiment of a comment
def analyze_sentiment(comment):
    score = sia.polarity_scores(comment)    # gives dictionary with scores
    compound = score["compound"]            # compound is a single score summarizing sentiment
    if compound >= 0.05:                    # checking score with labels
        return "Positive"
    elif compound <= -0.05:
        return "Negative"
    else:
        return "Neutral"


# trigger analysis from the GUI
def analyze_from_gui():
    url = url_entry.get().strip()      # get the url from entry box and strip it
    video_id = extract_video_id(url)   # get the video id from the url

    if not video_id:     # if video id is not present
        messagebox.showerror("Invalid URL", "Please enter a valid YouTube video URL.")
        return

    output_box.delete(1.0, tk.END)
    output_box.insert(tk.END, "Fetching comments...\n\n")
    root.update()

    try:
        comments = get_youtube_comments(video_id, max_comments=200)
        for comment in comments:     # get each comment from comments
            sentiment = analyze_sentiment(comment)   # check sentiment
            output_box.insert(tk.END, f"Comment : {comment}\nSentiment :", "comment")   # insert comment in O/P
            output_box.insert(tk.END, f" {sentiment}\n\n", sentiment)    # insert sentiment based on which colour is selected
    except Exception as e:
        messagebox.showerror("Error", str(e))     # to handle any error

# GUI setup
root = tk.Tk()
root.title("YouTube Video Comments Sentiment Analyzer")
root.geometry("800x600")

# Input label and entry
ttk.Label(root, text="YouTube Video URL (for YT shorts please add 'v=' at start of ID in URL) :").pack(pady=5)
url_entry = ttk.Entry(root, width=80)
url_entry.pack(pady=5)

# Analyze button
analyze_button = ttk.Button(root, text="Analyze Comments", command=analyze_from_gui)
analyze_button.pack(pady=10)

# Scrollable output box
output_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=100, height=25)
output_box.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

# tag configuration for coloured sentiments and comments
output_box.tag_config("Positive", foreground="green")
output_box.tag_config("Negative", foreground="red")
output_box.tag_config("Neutral", foreground="orange")
output_box.tag_config("comment", foreground="black")

# Start GUI loop
root.mainloop()
