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

# FUNCTION - check blog
def check_blog(blog):

    if 'blog' in client.blog_info(blog):
        return True
    
    return False

# FUNCTION - clean text
def process(txt, legacy=False, indent=False, divider=False):

    # put text into bs4
    soup = BeautifulSoup(txt, 'html.parser')

    # separator tags
    seps = ["p", "div", "br", "li", "h1", "h2", "h3"]
    for sep in soup.find_all(seps):
        sep.append(' ')

    # remove all blockquotes / indents
    if legacy or indent:
        for tag in soup.find_all('blockquote'):
            tag.decompose()

    # remove title & other user's post
    if legacy:
        title = soup.find(re.compile(f'^(header|h[1-6])$'))
        if title: title.decompose()

        tag = soup.find('a')
        if tag: tag.decompose()

    # remove everything before photo divider & remove images
    img = soup.find('img')
    if img:
        if divider: 
            for tags in list(img.find_all_previous(string=True)):
                tags.decompose()
        img.decompose()

    # back to normal text processing
    # remove tags
    for tag in soup.find_all(class_='tumblelog'):
       tag.decompose()

    # remove html tags
    txt = soup.get_text()

    # remove colon if legacy post
    if legacy and ':' == txt[1]: txt = txt[2:] 

    return txt

# FUNCTION - remove punctuation
def punctuation(clean_txt):

    # special handling for some punc
    misc_punc = ['—', '…', '...']
    for punc in misc_punc:
        clean_txt = clean_txt.replace(punc, ' ')

    return re.sub(r'[^\w\s]+', '', clean_txt)

# FUNCTION - get wordcount
def wordcount(clean_txt):
    return len(clean_txt.split())

# FUNCTION - get data for 20 posts
def get_twenty(blog, tag, offset=0):
    return client.posts(blogname=blog, filter='raw', offset=offset, tag=tag)

# FUNCTION - compile posts
def compile(posts, blog, legacy=False, indent=False, divider=False, 
            posts_lst=None):

    # initialize list
    if posts_lst is None:
        posts_lst = []

    # iterate through posts & run through other functions
    for i in range(len(posts)):
    
        post = posts[i]['trail'][-1]
    
        if i == 0 and post['blog']['name'] != blog:
            continue
        
        else:
            txt = process(post['content_raw'], legacy, indent, divider)
            clean_txt = punctuation(txt)
                
            posts_lst.append({
                'url': posts[i]['post_url'],
                'unedited': txt[:70] + '...',
                'text': clean_txt,
                'wc': wordcount(clean_txt)
            })
    
    return posts_lst

# FUNCTION - get data for all posts within tag (parse through every 20)
def get_posts(blog, tag, legacy=False, indent=False, divider=False):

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
    return compile(posts=posts, blog=blog, legacy=legacy, indent=indent, 
                   divider=divider)

# FUNCTION - sum word count
def total_wc(posts_dict):
    total = 0
    for v in posts_dict:
        total += v['wc']

    return total
        
