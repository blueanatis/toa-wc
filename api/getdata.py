# imports
import os
import json
import re
import math
# from dotenv import load_dotenv
import pytumblr
from bs4 import BeautifulSoup
# from txtprocessing import process, punctuation, wordcount, clear_duplicates
from api.txtprocessing import process, punctuation, wordcount, clear_duplicates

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

# FUNCTION - get ask from partner's blog
def get_ask(post):

    # once last post, compile title & body
    title = post[0]['content_raw']
    body = post[-1]['content_raw']
    soup = BeautifulSoup(title + body, 'html.parser')

    # remove tags here so it isn't registered as link
    for tag in soup.find_all(class_='tumblelog'):
        tag.decompose()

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

        if 'asking_name' in output:
            return output

    return None

# FUNCTION - get data for 20 posts
def get_twenty(blog, tag, offset=0):
    return client.posts(blogname=blog, filter='raw', offset=offset, tag=tag)

# FUNCTION - add posts to posts_lst
def add_posts(lst, content, url_src, legacy=False, indent=False, divider=False,
              cut_after=True):
    txt = process(content, legacy, indent, divider, cut_after)
    clean_txt = punctuation(txt)
                    
    lst.append({
        'url': url_src,
        'unedited': txt[:100] + '...',
        'text': clean_txt,
        'wc': wordcount(clean_txt)
    })

    return lst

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
            posts_lst = add_posts(posts_lst, post['content_raw'], 
                                  posts[i]['post_url'], legacy, indent, divider)

            # check to get ask info if applicable
            if starting_ask and i == len(posts) - 1:
                post = get_ask(posts[i]['trail'])

                if post is None:
                    content = posts[i]
                    url = content['parent_post_url']
                else:
                    content = post['posts'][0]
                    url = content['post_url']

                src = 'question' if content['asking_name'] == blog else 'answer'

                posts_lst = add_posts(posts_lst, content[src], url, 
                                      legacy, indent, divider)

            # handle photo dividers
            if divider and i == len(posts) - 1:

                post = posts[i]['trail'][0]

                if post['blog']['name'] != blog:
                    content = post['content_raw']
                    url = posts[i]['parent_post_url']
                    cut_after = False

                    posts_lst = add_posts(posts_lst, content, url, 
                                        legacy, indent, divider, cut_after)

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

    with open('test.json', 'w') as f:
        json.dump(posts, f, indent=4)

    # compile posts into dict
    return compile(posts=posts, blog=blog, legacy=legacy, indent=indent, 
                   divider=divider, starting_ask=starting_ask,
                   last_post=last_post)