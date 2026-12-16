"""Discord-only rehearsal. Manual checkpoints and separate receipts."""
from pathlib import Path
import json, sys
from discord_flow import main
topics = [
("Kenapa habis pindah tugas, pikiran masih nyangkut di kerjaan tadi?",97,"Leroy, 2009, Attention residue"),
("Udah baca chat, kok rasanya udah balas juga?",95,"Marsh dkk., 1997, Activation of completed intentions"),
("Kenapa tugas yang kita kira cuma 10 menit malah makan sejam?",94,"Buehler dkk., 1994, Planning fallacy"),
("File udah siap, kok malah lupa dilampirin?",92,"Einstein & McDaniel, 1990, Prospective memory"),
("Kenapa notifikasi yang nggak dibuka pun bisa ganggu fokus?",91,"Stothart dkk., 2015, Attentional cost of receiving a cell phone notification"),
("Baru mau tidur, kok malah inget kerjaan besok?",90,"Scullin dkk., 2018, Bedtime writing"),
("Kenapa typo di dokumen sendiri susah kelihatan?",88,"Pilotti dkk., 2004, Text familiarity and proofreading"),
("Kenapa kita lebih inget lokasi file daripada isinya?",87,"Sparrow dkk., 2011, Google effects on memory"),
("Kalau jadwal udah dicatat, kenapa masih suka kelewat?",85,"Gollwitzer, 1999, Implementation intentions"),
("Kok bisa lupa mau ambil apa pas masuk kamar?",82,"Radvansky dkk., 2011, Walking through doorways")]
def run(cmd):
    d=Path('runs/simulasi-01')
    d.mkdir(parents=True,exist_ok=True)
    if cmd=='ballot':
        if (d/'ballot.id').exists():
            raise SystemExit('Sudah pernah dicoba. Cek ballot.id dan riwayat Discord, jangan kirim ulang.')
        if not main('check',d):
            raise SystemExit('Bot tidak terverifikasi')
        data=[dict(title=t,weight=w,source=s) for t,w,s in topics]
        (d/'topics.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
        mid=main(cmd,d)
        return 'https://discord.com/channels/930730138310692875/1572869528201859143/'+mid
    if cmd=='rank':
        if (d/'rank.json').exists():
            return json.loads((d/'rank.json').read_text())
        return main(cmd,d)
    raise SystemExit('Pilih ballot atau rank')
if __name__=='__main__':
    print(run(sys.argv[1]))
