import json
def M(D,d):
    s=sorted(D);n=len(D);pk=0;last=-99;run=mx=0
    for i,x in enumerate(D):
        if x>=20:
            if i-last>8:pk+=1
            last=i
        run=run+1 if x<1 else 0;mx=max(mx,run)
    return '|'.join([f'{d:.0f}',f'{100*sum(x<.4 for x in D)/n:.1f}',f'{100*sum(x<1 for x in D)/n:.0f}',f'{s[n//2]:.1f}',str(pk),f'{pk/d*10:.2f}',f'{mx/10:.1f}'])
print('len|frozen%|nearly still%|median move|big cuts|per10s|longest still s')
for l in open('d.txt'):
    c,d,s=l.split();print(c,M([(int(x,36)/5.5)**2 for x in s],float(d)))
s="fkorrrttyztvssrpponooponnmmmlllllkkkkjkkkklmmnnqooonnlkifc5dghjkmopqrrstrppqqppqpponmmmnnljihf9ikklmnnoppoonqpqstsqoooonmkige8egikmoqqpruuqqkijjiiiiiiiihhhhhhhhhhhhhhhiiiijkopolhba8548eiluzponlmmmmmnoommmkkkklllkkjjjjiiijjjhhgfec9ioswyxyzjigeca87889bccdefnsnhhggfec9fjmorzgecbba99777686533445556789accb55667666677776567676777878898899999aa88a8a97aaacfhilmoooligfffgfeeedcdc99687acb6aceknfblnfeeeiedaa87777555adflorvrliife62254334554332222222532222224222224459dfmzfpxxuurrsrqrqpponmmlkig9ikmoqrstuuuvwwwwusrrqpqpomlliiiiiiifighghiihhiijjklmnnmnonnnuxyxxtrrqonmllkkjjiiijjjjjkkllxzzzyusrqqponmmkjiiggffe"
print('DAL1',M([(int(x,36)/5.5)**2 for x in s],60.4))
o=json.load(open('ours.json'))
for k,v in o.items():print(k,M(v['D'],v['d']))
