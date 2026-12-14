from flask import Flask
import redis
r = redis.Redis(host='redis', port=6379, decode_responses=True)

app = Flask(__name__)
@app.route('/')
def welcome():
    return '<h1>Welcome to my app!</h1>'

@app.route('/count')
def count():
    ncount = r.incr('visits')
    return f'<h1>Visits: {ncount}</h1>'


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

