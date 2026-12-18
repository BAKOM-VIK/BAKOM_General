# Usage: python3 -I make_eval_packet.py <reader-test.json> <sheets_dir> <layout-metrics.txt> <out.md> <name=label> [...]
# Builds the comparison sheet for the evaluator from fixed-code outputs only, with neutral labels.
import sys, subprocess, os, re
key, sheets, metrics, out = sys.argv[1:5]
mapping = dict(a.split('=') for a in sys.argv[5:])
here = os.path.dirname(os.path.abspath(__file__))
score = subprocess.run([sys.executable, '-I', os.path.join(here, 'score_readers.py'), key, sheets, '--misses'],
                       capture_output=True, text=True, check=True).stdout
met = open(metrics, encoding='utf-8').read()
def relabel(t):
    for name, lab in mapping.items():
        # sheet names look like "axes-opus"; metric rows start with the bare name
        t = re.sub(r'\b' + re.escape(name) + r'(?=-(opus|sonnet)\b)', lab, t)
        t = re.sub(r'(?m)^' + re.escape(name) + r'\b', lab, t)
        t = re.sub(r'(?m)^- ' + re.escape(name) + r'\b', '- ' + lab, t)
    return t
doc = []
doc.append('# Comparison of four arrangements (P1 to P4)')
doc.append('')
doc.append('Everything below was produced by fixed scripts from the readers\' answer sheets and from measurements of the pages. Nothing was edited by hand.')
doc.append('')
doc.append('## Reader test: scores by question group')
doc.append('Groups: A = pointing at one step, B = rules across steps, C = tracing a failure, D = strength of support and themes, E = the original diagram still readable.')
doc.append('Each arrangement was read by two readers on two different models ("opus", "sonnet"). A point is scored when the answer contains an expected phrase, so a correct paraphrase can show up as a miss: the missed points are listed with the answer text.')
doc.append('')
doc.append('```')
doc.append(relabel(score).rstrip())
doc.append('```')
doc.append('')
doc.append('## Layout measurements')
doc.append('The first table compares each arrangement with the original diagram ("loop 1"). The second gives the distance from a step card to where the layer states three things about that step. The third says how each is reached: inside the card, by scanning the same column or row, by a number that links the card to a numbered frame, or elsewhere.')
doc.append('')
doc.append('```')
doc.append(relabel(met).rstrip())
doc.append('```')
open(out, 'w', encoding='utf-8').write('\n'.join(doc) + '\n')
print('written', out, len('\n'.join(doc).split()), 'words')
