"""Procurement records used by the journey, the template library and the printable case.
All monetary examples are fictional SAR values before tax. No thresholds imply local law.
"""
from pathlib import Path
from operating_data import STEPS, ROLES
from policy_data import CLAUSES
ROOT = Path(__file__).resolve().parent
BEGIN = tuple(s['key'] for s in STEPS)
def parse(text):
    def split(line, size):
        pairs = tuple(tuple(x.strip().split('~')) for x in line.strip().split('|'))
        if len(pairs) != 2 or not all(len(side) == size and all(a.strip() for a in side) for side in pairs):
            raise ValueError(line)
        return list(zip(*pairs))
    records = {}
    for block in text.strip().split('\n\n'):
        header, title, principle, verdict, *body = block.strip().splitlines()
        key, anchor, clause, related = header.split()
        assert key not in records and anchor in BEGIN
        head = next(i for i, line in enumerate(body) if line.startswith('='))
        prompts = [split(line,3) for line in body[:head]]
        label, *cols = split(body[head][1:],5)
        ledger = [split(line,4) for line in body[head+1:]]
        assert 4 <= len(prompts) <= 6 and 2 <= len(ledger) <= 4
        stage = next(s for s in STEPS if s['key'] == anchor)
        records[key] = dict(key=key, stage=anchor, clause=clause, related=related.split(','), title=split(title,1)[0],
                            principle=split(principle,1)[0], result=split(verdict,1)[0], fields=prompts, ledger=ledger, columns=cols, label=label,
                            responsible=ROLES[stage['roles'][-1][0]], reviewer=ROLES[stage['roles'][-1][1]])
    return records
RECORDS = {}
for name in ('purchase','supply'):
    path = ROOT / ('records-' + name + '.txt')
    RECORDS.update(parse(path.read_text(encoding='utf8')))
assert tuple(RECORDS)[:17] == BEGIN
assert all(all(code in RECORDS for code in row['related']) for row in RECORDS.values())
assert all(row['clause'] in CLAUSES for row in RECORDS.values())

# Who prepares and checks the evidence on a form. Actual decision rights stay
# with each activity's RACI, approved delegation and any specialist sign-off.
CHECKS = {
    'need':'US', 'funding':'FH', 'scope':'TU', 'route':'BH', 'qualify':'BG', 'pack':'BH',
    'tender':'BG', 'evaluate':'EF', 'award':'HD', 'contract':'CL', 'mobilise':'CT',
    'order':'BH', 'receive':'RT', 'pay':'PF', 'performance':'CT', 'change':'CF',
    'exit':'CH', 'inventory':'RU', 'continuity':'TX', 'exception':'BG', 'integrity':'MG',
    'service':'CT','technology':'TX', 'cyber':'TX', 'logistics':'BR', 'quality':'RT',
    'viability':'FH','responsible':'XG','agent':'XG'
}
assert tuple(CHECKS)==tuple(RECORDS)
for i,(k,record) in enumerate(RECORDS.items(),1):
    maker,checker = CHECKS[k]
    assert maker != checker
    record.update(code=('R%02d'%i if i<=17 else 'S%02d'%(i-17)),
                  responsible=ROLES[maker],reviewer=ROLES[checker])
