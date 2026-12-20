from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

out='Answers.docx'
doc=Document()
sec=doc.sections[0]
sec.top_margin=Inches(.72); sec.bottom_margin=Inches(.72); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
styles=doc.styles
styles['Normal'].font.name='Aptos'; styles['Normal'].font.size=Pt(10.5)
styles['Heading 1'].font.name='Aptos Display'; styles['Heading 1'].font.size=Pt(15); styles['Heading 1'].font.color.rgb=RGBColor(0,91,155)
styles['Title'].font.name='Aptos Display'; styles['Title'].font.size=Pt(24); styles['Title'].font.color.rgb=RGBColor(198,20,40)

title=doc.add_paragraph(style='Title'); title.alignment=WD_ALIGN_PARAGRAPH.CENTER; title.add_run('Double Ratchet Chat Lab — Answers')
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('IT4010E · Introduction to Cryptography and Security'); r.bold=True
p=doc.add_paragraph('Draft for group review. Benchmark values are one local run and are environment-dependent.'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER

items=[
('1. DH ratchet once every ten messages',[
'Yes, an eavesdropper who never steals a key still cannot feasibly distinguish encrypted messages from random under the security assumptions of the encryption and key-derivation functions. Between DH updates, the symmetric chain ratchets to a fresh one-time message key for each message, so the receiver’s current message key does not repeat. Less frequent DH updates do not expose plaintext to a passive observer, but they reduce how often the protocol can recover from a later compromise and increase the amount of state exposed if chain state is stolen.'
]),
('2. Never change DH keys',[
'The symmetric ratchet can still provide some forward secrecy for past message keys if old chain/message keys are securely erased. However, without new DH contributions, compromise of the current chain/root state can let an attacker derive future keys on that chain, so break-in recovery is lost. Keeping DH keys forever also makes compromise of long-term material more damaging.'
]),
('3. Longest sending chains',[
'Alice’s longest uninterrupted sending chain is 2 messages: messages 1 and 2 occur before Bob replies. Bob’s longest is 1 message: he sends message 3, receives Alice’s message 4, then sends message 5. A DH ratchet step is triggered when a party receives a new ratchet public key, so Bob’s message 5 follows Alice’s ratchet step. (If the course defines “sending chain” strictly as messages before receiving a peer message, state this convention when presenting.)'
]),
('4. Security property in the locker-code scenario',[
'This is forward secrecy. Message 3’s message key is derived from an earlier chain key and is erased as the receive chain advances. Stealing Alice’s current state just before she sends message 4 does not reconstruct the already deleted key needed for Bob’s earlier locker-code message. Deleting Bob’s message from Alice’s UI is not itself the cryptographic reason.'
]),
('5. Government access risks',[
'Criminals may avoid the monitored application, use a different encryption tool, or exchange information offline, so a government decryption facility may not give access to their communications. For normal users, the government key and escrow mechanism become high-value targets: compromise or abuse could expose many message keys, create surveillance risk, and reduce confidence in end-to-end privacy.'
]),
]
for heading,paras in items:
    doc.add_heading(heading,level=1)
    for t in paras: doc.add_paragraph(t)

doc.add_heading('6. ECDSA vs RSA benchmark',level=1)
doc.add_paragraph('The supplied src/question_6_code.py was run once in this environment (Python 3.12.6, supplied PyCryptodome 3.20.0). The captured raw output is in question6-benchmark.txt.')
t=doc.add_table(rows=1,cols=4); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Light Shading Accent 1'
for c,txt in zip(t.rows[0].cells,['Algorithm','Key generation','Signing','Signature length / verify']): c.text=txt
for row in [('ECDSA P-384','1.74 ms','2.50 ms','96 B / 2.43 ms'),('RSA-4096 PSS','1204.53 ms','20.33 ms','512 B / 1.80 ms')]:
    cells=t.add_row().cells
    for c,txt in zip(cells,row): c.text=txt
for row in t.rows:
    for cell in row.cells: cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
p=doc.add_paragraph('In this single run ECDSA generated keys and signed faster and produced shorter signatures; RSA verification was slightly faster. This microbenchmark is noisy and hardware/runtime dependent, not a universal guarantee.')
doc.save(out)
check=Document(out)
assert len(check.tables)==1 and len(check.tables[0].rows)==3
assert 'forward secrecy' in '\n'.join(p.text for p in check.paragraphs).lower()
print('SAVED',out,'paragraphs',len(check.paragraphs),'table_rows',len(check.tables[0].rows))
