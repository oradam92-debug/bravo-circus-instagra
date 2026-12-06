# dry-run a candle-night script: skip render loops, dump timeline json
import ast, sys, json, os
src=sys.argv[1]; tlp=sys.argv[2]
code=open(src).read(); tree=ast.parse(code)
def heavy(node):
    s=ast.unparse(node)
    return ('enc.write' in s) or ('enc.close' in s) or ('check_safe' in s and not isinstance(node,ast.FunctionDef))
body=[]
for n in tree.body:
    if isinstance(n,(ast.For,ast.While)) and heavy(n): continue
    if isinstance(n,(ast.Assign,ast.Expr)) and heavy(n):
        s=ast.unparse(n)
        if 'check_safe' in s and 'enc.close' in s: body.append(ast.parse('ok=True').body[0]); continue
        if 'check_safe' in s: body.append(ast.parse('ok=True').body[0]); continue
        continue
    body.append(n)
tree.body=body
os.chdir('/home/claude/bravo-circus-instagra')
sys.argv=[src,'/tmp/rs/dummy.mp4',tlp]
g={'__name__':'__main__','__file__':src}
exec(compile(tree,src,'exec'),g)
