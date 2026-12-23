import subprocess,sys
W,S=sys.argv[1:3]
def cut(v,old,new=""):
    r=subprocess.run([sys.executable,S,"edit",f"{W}/src-{v}/prevent-drift/SKILL.md",old,new]); r.returncode and sys.exit(1)
# rule A: point to the owner instead of restating (targets restate-config)
cut("ref","Every fact has exactly one owner. Everywhere else names the owner instead of restating it.\n","Every fact has exactly one owner.\n")
cut("ref","""A doc that restates a config value is a copy. A doc that names the config file is a reference.

```markdown
Bad:  Hidden files: CLAUDE.md, README.md, skills, .claude
Good: Hidden files are listed under `:hidden` in `logseq/config.edn`
```

""")
cut("ref","2. **Delete the copy. Do not synchronise it.** Replace it with a reference to the owner.\n3. If a mechanism genuinely needs the text inline - a hook that must inject it without reading a\n   skill - then make one file the source and have the mechanism read that file at runtime. One\n   file, read twice, is not a copy.\n4.","2.")
cut("ref",'| "The reader needs it here too" | The reader needs a pointer here. Pointers do not drift |\n')
cut("ref",'| "One is for humans, one is for agents" | Two audiences, one fact, still one owner - the other side gets a reference |','| "One is for humans, one is for agents" | Two audiences, one fact, still one owner |')
# rule B: copies that disagree are a bug to report, the executable wins (targets drifted-copies)
cut("dis","| What executes - config files, scripts, hooks, manifests, CI | The values | True by construction: it is what actually runs |\n","| What executes - config files, scripts, hooks, manifests, CI | The values | - |\n")
cut("dis","| When a doc and a config disagree | Treat it as a bug report, not a formatting nit |\n")
cut("dis","4. Where the copies already disagree, the executable owner is right and the prose is wrong, unless\n   the prose states a decision the executable never implemented - then the executable is the bug.\n")
cut("dis",'| "The wording differs, so it is not duplication" | Differing wording of the same fact is drift that already started |\n')
