"""Allow long selections to take a second line without replacing native pickers."""
from pathlib import Path

PAGES = {
    'allocation','assessment','ai','audit','books','brief','calculators','careers','contact','decision',
    'desk','dictionary','insights','invoice','journal','lab','lines','library','library/linkedin','workbench','workbooks',
}


def enlarged(root, fingerprint):
    # Use the selected option as the source of truth. Native value assignment and
    # form.reset() do not always fire input events.
    here=Path(__file__).parent
    rules=(here/'select_text.css').read_text(encoding='utf8')
    rules+=''.join(
        f'\n.zoom-ready:has(>select option[data-zoom="{i}"]:checked)>.zoom-label::before'
        f'{{content:attr(data-label-{i})}}' for i in range(1,25)
    )
    css=fingerprint(root,'large-type',rules.encode('utf8'),'css')
    js=fingerprint(root,'large-type',(here/'select_text.js').read_bytes(),'js')
    return f'<link rel="stylesheet" href="{css}"><script src="{js}" defer></script>'


def prepare(root):
    assets=root/'assets'
    helper=Path(__file__).with_suffix('.js').read_bytes()
    css=Path(__file__).with_suffix('.css').read_bytes()
    for name in ('careers','guide','sp-desk','sp-ai','sp-roadmap','value13','template13'):
        sheet=assets/(name+'.css')
        with sheet.open('ab') as f:
            f.write(b'\n'+css)
        for folder in (assets,assets/'paired') if name=='careers' else (assets,):
            script=folder/(name+'.js')
            body=script.read_bytes()
            if name=='careers':
                marker=b'  function setRange(){'
                if body.count(marker)!=1:
                    raise ValueError('Unknown salary reference picker')
                body=body.replace(marker,b'  const fitSalary=fitChoice(ref);\n'+marker+b'\n    fitSalary();')
            if name=='value13':
                marker=b"const choice = section.querySelector('#sv13-choice');"
                refresh=b'choice.value = active.id;'
                if body.count(marker)!=1 or body.count(refresh)!=1:
                    raise ValueError('Unknown value selector')
                body=body.replace(marker,marker+b'\n    const fitTopic=fitChoice(choice);')
                insertion=b'    panels.forEach(model);'
                if body.count(insertion)!=1:
                    raise ValueError('Unknown worked example list')
                body=body.replace(insertion,insertion+b'\n'+Path(__file__).with_name('value-entry.js').read_bytes()+b'\n')
                body=body.replace(refresh,refresh+b'\n      fitTopic();\n      if(initiated)cancelJump();else alignCase();')
            if name=='template13':
                marker=b"const menus = Array.from(page.querySelectorAll('[data-pb-filter]'));"
                reset=b"menus.forEach(menu => {menu.value = '';});"
                if body.count(marker)!=1 or body.count(reset)!=1:
                    raise ValueError('Unknown playbook filters')
                body=body.replace(marker,marker+b'\n  const fitMenus=menus.map(fitChoice);')
                apply=b'  function apply() {'
                if body.count(apply)!=1:
                    raise ValueError('Unknown playbook filter refresh')
                body=body.replace(apply,apply+b'\n    fitMenus.forEach(sync=>sync());')
                body=body.replace(reset,reset+b'\n    fitMenus.forEach(sync=>sync());')
            script.write_bytes(b"(()=>{\n'use strict';\n"+helper+b'\n;\n'+body+b'\n})();\n')
