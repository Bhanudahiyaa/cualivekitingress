import redis, json, time
r = redis.Redis(host='localhost', port=6379, db=0)
def p(d): r.publish('cua:commands', json.dumps(d)); time.sleep(1)
p({'action':'goto','url':'https://www.google.com'})
p({'action':'type','selector':'input[name=q]','text':'zineps.com'})
p({'action':'click','selector':'h3'})
p({'action':'screenshot','path':'/tmp/cua_search.png'})
print('sent')
