from flask import Flask,request,jsonify
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import binascii,requests,time,threading
from concurrent.futures import ThreadPoolExecutor,as_completed
import os

# استيراد الملفات المحلية
try:
    from secret import key,iv
    import uid_generator_pb2
    from zitado_pb2 import Users
except ImportError:
    # للتنفيذ المحلي إذا كانت الملفات في نفس المجلد
    import sys
    sys.path.append(os.path.dirname(__file__))
    from secret import key,iv
    import uid_generator_pb2
    from zitado_pb2 import Users

app=Flask(__name__)
MAX_WORKERS=100
INTERVAL_SECONDS=2
INFO_TOKENS=[
("4341339912","ZIXC48KFHO6I"),
("4341339914","ZIXDM1CJB4HU"),
("4341339916","ZIXFBWXQUV9D"),
("4341339913","ZIXP4CI2ZCBT"),
("4341339977","ZIX417VXOB8I"),
("4341339986","ZIXJIQ7QFZOM"),
("4341339985","ZIXYGHCSKHXA"),
("4341339994","ZIXVXSA9BNWP"),
("4341340009","ZIX1ORR6LMQN"),
("4341340049","ZIX4LNMDLG1G"),
("4341340050","ZIXEXV0Z1YKS"),
("4341340055","ZIXKWLKLCSRW"),
("4341340065","ZIXSDWNVUALY"),
("4341340094","ZIXASVWTIBXA"),
("4341340344","ZIXO1LF7CK1Y"),
("4341340360","ZIXFPSCFQOKC"),
("4341340358","ZIXIJIF4HVT9"),
("4341340359","ZIXHUFKBEPKB"),
("4341340422","ZIXOZ954QJBH"),
("4341340449","ZIXIMG5COYUP"),
("4341340453","ZIXQGQVRFX5O"),
("4341340454","ZIXVLEVIMRLJ"),
("4341340456","ZIXFY4XJGNLK"),
("4341340499","ZIXWTGMZ1DTJ"),
("4341340507","ZIXB41QXOUND"),
("4341340520","ZIX3RO5EULZL"),
("4341340521","ZIXTKL6HFL2J"),
("4341340550","ZIXETAHI47IX"),
("4341340571","ZIXBIXYEYGUK"),
("4341340577","ZIX6YUW7EMMS"),
("4341340578","ZIXHXKEG2ZPT"),
("4341340594","ZIXTEIP35LIC"),
("4341340596","ZIX1AUP7A4OJ"),
("4341340633","ZIX3NJP69JWB"),
("4341341349","ZIXCPZEUQPY1"),
("4341341350","ZIXYWF4C7ZR3"),
("4341341351","ZIXRZVRL79DY"),
("4341341353","ZIXPUJUBRDQQ"),
("4341341343","ZIXDAURBI1LA"),
("4341341451","ZIXFI1901MJX"),
("4341341453","ZIXB8SIIM27V"),
("4341341455","ZIXI1DY0IKZT"),
("4341341458","ZIXIPACV5HI0"),
("4341341467","ZIXPAA8FQUAX"),
("4341341543","ZIXOB2SIQ9OU"),
("4341341546","ZIXPS9UW5XBC"),
("4341341548","ZIXH6O7TM0RX"),
("4341341554","ZIXLPGDD03XG"),
("4341341562","ZIXCR5SN8L6I"),
("4341342108","ZIXCGMNGPDIE"),
("4341342109","ZIXMS53VOSXT"),
("4341342107","ZIX2TZODZVLF"),
("4341342110","ZIX0KLDE1WQB"),
("4341342111","ZIXHCNL8NG1D"),
("4341342343","ZIXAYVZSWIPA"),
("4341342347","ZIX9ZJKK5EU7"),
("4341342357","ZIXI06ZAHBUY"),
("4341342358","ZIXBYI1EGYEH"),
("4341342376","ZIXU7MXNEEHV"),
("4341342441","ZIXFJTWJRUTQ"),
("4341342445","ZIXSZ8VO9KWL"),
("4341342448","ZIX57CQTJ53F"),
("4341342454","ZIXO5BABVSBQ"),
("4341342471","ZIXNAQED4YSA"),
("4341342517","ZIXIZAOR55JS"),
("4341342519","ZIXKFTYU3MCG"),
("4341342520","ZIXFUTTVG66F"),
("4341342536","ZIXC9NFO1DOI"),
("4341342538","ZIX2XWDO2ODL"),
("4341342576","ZIXL22WGVLI5"),
("4341342582","ZIX4SPAQXBEU"),
("4341342586","ZIXN6BJMTPEF"),
("4341342585","ZIXBSJA3DZBF"),
("4341342593","ZIXEJB2CEUVX"),
("4341343327","ZIXBQOQO1MIZ"),
("4341343326","ZIXRDDTHAK5X"),
("4341343350","ZIXQ5X1RG55A"),
("4341343355","ZIXXCPNMTV6Y"),
("4341343396","ZIXO6ODF5GQZ"),
("4341343416","ZIXGBLOJLZLS"),
("4341343449","ZIXV8SOXG5XA"),
("4341343434","ZIXOP1DTIRND"),
("4341343446","ZIXDA3RTOGXQ"),
("4341343482","ZIX0H8JGGJSY"),
("4341343514","ZIX90S4LKZPC"),
("4341343497","ZIXBVRQRJVGS"),
("4341343531","ZIXL9LBMDWWS"),
("4341343532","ZIXYKUKHWPRF"),
("4341343583","ZIXDBH6S8M9M"),
("4341343585","ZIXDZZJ1KJKI"),
("4341343596","ZIXVQCIZSDII"),
("4341343601","ZIXXSOU7USTN"),
("4341343623","ZIXWKDNDY6J1"),
("4341343646","ZIXU8OD4YETN"),
("4341344342","ZIXUYWLNT5GZ"),
("4341344354","ZIX4CBV3JAXO"),
("4341344361","ZIXSZQBPL0EU"),
("4341344385","ZIX7TLJK6WEQ"),
("4341344370","ZIX6QZUXSH7R")
]
executor=ThreadPoolExecutor(max_workers=MAX_WORKERS)
active_visits={}
active_visits_lock=threading.Lock()

def get_jwt_token(uid,pw):
    url=f"https://ch9ayfa-jwt-all.up.railway.app/get?uid={uid}&password={pw}"
    try:
        r=requests.get(url,timeout=5)
        if r.status_code==200:return r.json().get("token")
    except:return None

def create_protobuf(uid,garena=1):
    m=uid_generator_pb2.uid_generator()
    m.saturn_=uid;m.garena=garena
    return m.SerializeToString()

def protobuf_to_hex(d):return binascii.hexlify(d).decode()

def encrypt_aes(h,k,ivv):
    c=AES.new(k.encode()[:16],AES.MODE_CBC,ivv.encode()[:16])
    return binascii.hexlify(c.encrypt(pad(bytes.fromhex(h),AES.block_size))).decode()

def decode_hex(h):
    u=Users();u.ParseFromString(binascii.unhexlify(h));return u

def apis(enc,t):
    h={'User-Agent':'Dalvik/2.1.0','Connection':'Keep-Alive','Authorization':f'Bearer {t}','X-Unity-Version':'2018.4.11f1','X-GA':'v1 1','ReleaseVersion':'OB51','Content-Type':'application/x-www-form-urlencoded'}
    try:
        r=requests.post('https://clientbp.ggblueshark.com/GetPlayerPersonalShow',headers=h,data=bytes.fromhex(enc),timeout=8)
        if r.status_code==200:return r.content.hex()
    except:return None

def fetch_with_token(uid,tk,tp):
    t=get_jwt_token(tk,tp)
    if not t:return None
    try:
        enc=encrypt_aes(protobuf_to_hex(create_protobuf(int(uid))),key,iv)
        data=apis(enc,t)
        if not data:return None
        r=decode_hex(data)
        if not r or not r.basicinfo:return None
        u=r.basicinfo[0]
        return{"username":u.username,"level":u.level,"region":u.region,"visits":getattr(u,"visitcount",0)}
    except:return None

def fetch_results_in_batches_with_tokens(uid,tks):
    with ThreadPoolExecutor(max_workers=min(len(tks),MAX_WORKERS))as ex:
        fs=[ex.submit(fetch_with_token,uid,t[0],t[1])for t in tks]
        for f in as_completed(fs):
            try:
                r=f.result()
                if r:return r
            except:pass
    return None

def continuous_worker(uid,tks):
    while True:
        with active_visits_lock:
            if uid not in active_visits or not active_visits[uid]:print("STOP");break
        r=fetch_results_in_batches_with_tokens(uid,tks)
        print("OK" if r else "FAIL")
        time.sleep(INTERVAL_SECONDS)

@app.route("/ban_visit",methods=["GET"])
def start_visit():
    uid=request.args.get("uid","")
    if not uid.isdigit():return jsonify({"error":"invalid"}),400
    with active_visits_lock:
        if uid in active_visits and active_visits[uid]:return jsonify({"status":"running"}),200
        active_visits[uid]=True
    threading.Thread(target=continuous_worker,args=(uid,INFO_TOKENS),daemon=True).start()
    return jsonify({"status":"done"}),200

@app.route("/stop_visit",methods=["GET"])
def stop_visit():
    uid=request.args.get("uid","")
    if not uid.isdigit():return jsonify({"error":"invalid"}),400
    with active_visits_lock:
        if uid in active_visits:active_visits[uid]=False;return jsonify({"status":"stop"}),200
    return jsonify({"error":"none"}),404

# هذا السطر مهم جداً لـ Vercel
app = app