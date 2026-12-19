# imports
import os
import json
import re
import math
from http.server import BaseHTTPRequestHandler
# from dotenv import load_dotenv
import pytumblr
# import pprint
from bs4 import BeautifulSoup

# import keys to os.environ - comment out!!
# load_dotenv()

# CONSTANTS - get keys & set base API URL within Vercel
C_KEY = os.environ.get('CONSUMER_KEY', '')
C_SECRET = os.environ.get('CONSUMER_SECRET', '')
O_TOKEN = os.environ.get('OAUTH_TOKEN', '')
O_SECRET = os.environ.get('OAUTH_SECRET', '')

# authenticate with constants
client = pytumblr.TumblrRestClient(C_KEY, C_SECRET, O_TOKEN, O_SECRET)

# FUNCTION - get clean text & wordcount from raw text
def wordcount(post_txt):
    soup = BeautifulSoup(post_txt, "html.parser")

    txt = soup.get_text(separator=' ', strip=True)
    clean_txt = re.sub(r'[^\w\s]+', '', txt)

    return clean_txt, len(clean_txt.split()), txt

# FUNCTION - get data for 20 posts
def get_twenty(blog, tag, offset=0):
    return client.posts(blogname=blog, filter='raw', offset=offset, tag=tag)

# FUNCTION - compile posts
def compile(posts, blog, posts_dict=None):

    if posts_dict is None:
        posts_dict = []
    
    for i in range(len(posts)):
    
        post = posts[i]['trail'][-1]
    
        if i == 0 and post['blog']['name'] != blog:
            continue
        
        else:
            txt = post['content_raw']
            id = post['post']['id']
    
            raw_txt = wordcount(txt)
                
            posts_dict.append({
                'url': posts[i]['post_url'],
                'unedited': raw_txt[2][:70] + '...',
                'text': raw_txt[0],
                'wc': raw_txt[1]
            })
    
    return posts_dict

# FUNCTION - get data for all posts within tag (parse through every 20)
def get_posts(blog, tag):

    # get first 20 posts & other data
    output = get_twenty(blog, tag)

    # count post count
    post_count = output['total_posts']

    # get number of iterations
    iter = math.ceil(post_count / 20)

    # add all posts to list, parsing through groups of 20 posts
    posts = []
    for j in range(iter):

        if j > 0: 
            offset = j * 20
            output = get_twenty(blog, tag, offset=offset)

        posts.extend(output['posts'])

    # compile posts into dict
    return compile(posts=posts, blog=blog)

# FUNCTION - sum word count
def total_wc(posts_dict):
    total = 0
    for v in posts_dict:
        total += v['wc']

    return total
        
