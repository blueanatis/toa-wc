from flask import Flask, render_template, request, jsonify
# from getdata import get_posts, total_wc
from api.getdata import get_posts, total_wc

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run', methods=['POST'])
def run():

    data = request.get_json()
    blog = data.get('blog').lower()
    tag = data.get('tag').lower()

    posts = get_posts(blog=blog, tag=tag)
    wc = total_wc(posts)
    
    return jsonify({'posts': posts, 'wc': wc})

# if __name__ == "__main__":
#     app.run(debug=True)