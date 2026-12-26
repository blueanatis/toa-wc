# imports
import re
from bs4 import BeautifulSoup
from urllib.parse import unquote

# FUNCTION - clean tags
def tag_clean(tag):

    tag = tag.removeprefix('#').lower()

    tag_pattern = r'([^/]+)/?$'
    parsed = re.search(tag_pattern, tag)

    if parsed:
        return unquote(parsed.group())

    return tag

# FUNCTION - clean text
def process(txt, legacy=False, indent=False, divider=False, cut_after=True):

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
    if img and divider: 
        if cut_after:
            for tags in list(img.find_all_previous(string=True)):
                tags.decompose()
        else:
            for tags in list(img.find_all_next(string=True)):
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
    misc_punc = ['—', '…', '...', '.', '⠀']
    for punc in misc_punc:
        clean_txt = clean_txt.replace(punc, ' ')

    return re.sub(r'[^\w\s]+', '', clean_txt)

# FUNCTION - get wordcount
def wordcount(clean_txt):
    return len(clean_txt.split())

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

# FUNCTION - sum word count
def total_wc(posts_dict):
    total = 0
    for v in posts_dict:
        total += v['wc']

    return total