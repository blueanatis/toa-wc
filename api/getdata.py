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

# FUNCTION - get ask from partner's blog
def get_ask(post):

    # once last post, compile title & body
    title = post[0]['content_raw']
    body = post[-1]['content_raw']
    soup = BeautifulSoup(title + body, 'html.parser')

    # check for first link that appears
    link = soup.find('a')

    if link:

        # if link exists, parse to get blog & post id
        url = link.get('href')
        url_pattern = r'//(.*?)\.tumblr\.com/post/(.*?)/|tumblr\.com/(.*?)/(.*?)/'
        ask_info = re.search(url_pattern, url)

        ask_blog = ask_info.group(3)
        ask_id = ask_info.group(4)

        # pull up post
        output = client.posts(blogname=ask_blog, filter='raw', id=ask_id)

        return output

    return None

# FUNCTION - remove punctuation
def punctuation(clean_txt):

    # special handling for some punc
    misc_punc = ['—', '…', '...', '.', '⠀']
    for punc in misc_punc:
        clean_txt = clean_txt.replace(punc, ' ')

    return re.sub(r'[^\w\s]+', '', clean_txt)

# FUNCTION - get wordcount
def wordcount(clean_txt):
    return len(clean_txt.split())

# FUNCTION - get data for 20 posts
def get_twenty(blog, tag, offset=0):
    return client.posts(blogname=blog, filter='raw', offset=offset, tag=tag)

# FUNCTION - add posts to posts_lst
def add_posts(lst, content, url_src, legacy=False, indent=False, divider=False):
    txt = process(content, legacy, indent, divider)
    clean_txt = punctuation(txt)
                    
    lst.append({
        'url': url_src,
        'unedited': txt[:100] + '...',
        'text': clean_txt,
        'wc': wordcount(clean_txt)
    })

    return lst

# FUNCTION - clear duplicates
def clear_duplicates(lst):
    checked = set()
    output_lst = []

    for dict in lst:
        item = tuple(sorted(dict.items()))
        if item not in checked:
            checked.add(item)
            output_lst.append(dict)

    return output_lst

# FUNCTION - compile posts
def compile(posts, blog, legacy=False, indent=False, divider=False, 
            starting_ask=False, last_post=False, posts_lst=None):

    # initialize list
    if posts_lst is None:
        posts_lst = []

    # iterate through posts & run through other functions
    for i in range(len(posts)):
    
        post = posts[i]['trail'][-1]

        # handling reblog of last post
        if i == 0 and last_post:
            continue
        
        else:
            posts_lst = add_posts(posts_lst, post['content_raw'], posts[i]['post_url'],
                                  legacy, indent, divider)

            # check to get ask info if applicable
            if starting_ask and i == len(posts) - 1:
                ask_output = get_ask(posts[i]['trail'])

                if ask_output is None:
                    content = posts[i]
                    url = content['parent_post_url']
                else:
                    content = ask_output['posts'][0]
                    url = content['post_url']

                src = 'question' if content['asking_name'] == blog else 'answer'

                posts_lst = add_posts(posts_lst, content[src], url, 
                                      legacy, indent, divider)

    # clear duplicates, if existing
    posts_lst = clear_duplicates(posts_lst)
    
    return posts_lst

# FUNCTION - get data for all posts within tag (parse through every 20)
def get_posts(blog, tag, legacy=False, indent=False, divider=False,
              starting_ask=False, last_post=False):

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
                   divider=divider, starting_ask=starting_ask,
                   last_post=last_post)

# FUNCTION - sum word count
def total_wc(posts_dict):
    total = 0
    for v in posts_dict:
        total += v['wc']

    return total
        
