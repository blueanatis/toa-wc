from flask import Flask, render_template, request, jsonify
# from getdata import get_posts, check_blog
# from txtprocessing import tag_clean, total_wc
from api.getdata import get_posts, check_blog
from api.txtprocessing import tag_clean, total_wc

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run', methods=['POST'])
def run():

    data = request.get_json()
    blog = data.get('blog').lower()
    tag = tag_clean(data.get('tag'))
    post_style = data.get('filters', [])

    legacy = 'legacy' in post_style
    indent = 'indent' in post_style
    divider = 'divider' in post_style
    starting_ask = 'ask' in post_style
    last_post = 'last-post' in post_style

    if check_blog(blog=blog):
        posts = get_posts(blog=blog, tag=tag, legacy=legacy, indent=indent, 
                        divider=divider, starting_ask=starting_ask,
                        last_post=last_post)
        wc = total_wc(posts)
    else:
        wc = -1
        posts = []
    
    return jsonify({'posts': posts, 'wc': wc})

# if __name__ == "__main__":
#     app.run(debug=True)