#!/usr/bin/env python3
"""Cherche un mot dans TOUS les iMessage (texte brut + attributedBody, où sont les longs messages).
Usage: chercher_imessage.py MOTIF_REGEX [depuis AAAA-MM-JJ] [chat_id]"""
import sqlite3,os,sys,re,datetime
pat=re.compile(sys.argv[1],re.I)
since=datetime.datetime.fromisoformat(sys.argv[2]).timestamp() if len(sys.argv)>2 else 0
chat=sys.argv[3] if len(sys.argv)>3 else None
c=sqlite3.connect(os.path.expanduser('~/Library/Messages/chat.db'))
q="select m.ROWID,m.date/1000000000+978307200,m.is_from_me,m.text,m.attributedBody,j.chat_id from message m join chat_message_join j on j.message_id=m.ROWID where m.date/1000000000+978307200>? "+("and j.chat_id=? " if chat else "")+"order by m.date desc"
for r,d,me,t,ab,ch in c.execute(q,(since+978307200-978307200+0,)+((chat,) if chat else ())):
    if t is None and ab:
        i=ab.find(b'NSString');s=ab[i+8:];k=s.find(b'\x2b');ln=s[k+1]
        if ln==0x81: ln=int.from_bytes(s[k+2:k+4],'little');st=k+4
        elif ln==0x82: ln=int.from_bytes(s[k+2:k+6],'big');st=k+6
        else: st=k+2
        t=s[st:st+ln].decode('utf8','ignore')
    if t and pat.search(t): print(ch,r,datetime.datetime.fromtimestamp(d),me,len(t),t[:300].replace('\n',' '))
