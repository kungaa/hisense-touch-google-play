import zipfile,hashlib,base64,subprocess,sys,os
src,dst,w=sys.argv[1:4]
b64=lambda d:base64.b64encode(hashlib.sha256(d).digest()).decode()
z=zipfile.ZipFile(src); names=[n for n in z.namelist()]
mf="Manifest-Version: 1.0\r\nCreated-By: 1.0\r\n\r\n"; secs=[]
for n in names:
    s=f"Name: {n}\r\nSHA-256-Digest: {b64(z.read(n))}\r\n\r\n"; secs.append((n,s)); mf+=s
sf=f"Signature-Version: 1.0\r\nSHA-256-Digest-Manifest: {b64(mf.encode())}\r\n\r\n"
for n,s in secs: sf+=f"Name: {n}\r\nSHA-256-Digest: {b64(s.encode())}\r\n\r\n"
k,c,p=w+'/k.pem',w+'/c.pem',w+'/CERT.SF'
subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-keyout',k,'-out',c,'-days','9000','-subj','/CN=local overlay'],check=True,capture_output=True)
open(p,'wb').write(sf.encode())
rsa=subprocess.run(['openssl','cms','-sign','-binary','-noattr','-md','sha256','-in',p,'-signer',c,'-inkey',k,'-outform','DER'],check=True,capture_output=True).stdout
with zipfile.ZipFile(dst,'w') as o:
    o.writestr('META-INF/MANIFEST.MF',mf); o.writestr('META-INF/CERT.SF',sf); o.writestr('META-INF/CERT.RSA',rsa)
    for n in names: o.writestr(zipfile.ZipInfo(n),z.read(n),zipfile.ZIP_STORED)
