import os
from flask import Flask
import redis

app = Flask(__name__)

redis_host =os.getenv('REDIS_HOST', 'redis')
redis_port = int(os.getenv('REDIS_PORT', 6379))
r = redis.Redis(host=redis_host, port=redis_port)

@app.route('/')
def welcome():
    return '<h1>Welcome to my app!</h1>'

@app.route('/count')
def count():
    ncount = r.incr('visits')
    return f'<h1>Visits: {ncount}</h1>'


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

