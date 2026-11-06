A simple JSON loader and value renderer, using only py3 stdlib + `yq`.

# Usage
To process a merge, import `user_conf_ymap.merge` and use:
```python
merge_value(definitions, template)      # to expand one literal
merge_values(definitions, placeholders) # on a container with literal values
run_merge(pipeline, source, select)     # to run a configured merge pipeline
```

Or call the CLI (via command script, or module):
```bash
uc-ymap merge example/myset.yml
python -m userconf_ymap merge example/myset.yml
```

## Example
```yaml
definitions:
  myset:
    key: 123
maps:
  myconfigA:
    placeholderkey: "{key|hex}"
```
Output:
```
{"placeholderkey": "0x7b"}
```

See [myset.yml](example/myset.yml) at the examples/ folder for the inputs, run
them like:
```bash
# profile: settings; prints JSON object lines
uc-ymap merge example/myset.yml
python -m userconf_ymap merge example/myset.yml
# ... or JSON strings
uc-ymap merge -M :.maps.myconfigA -S example/myset.yml placeholderkey

# profile: srgb-hex-names
uc-ymap -vv merge example/themeset.yml i3wm_client
# alternative definition syntax
uc-ymap merge --defines=yrgb:.colors.i3wm_default_alt1 --profile=srgb-hex-names example/themeset.yml
uc-ymap merge --defines=yrgb:.colors.i3wm_default_alt2 --profile=srgb-hex-names example/themeset.yml
# single-string templates; prints a JSON string (one line)
uc-ymap merge -S example/themeset.yml i3wm_client_config
```

## Merge pipeline

A pipeline has two selector inputs that determine the resolvers used to
retrieve definitions and configuration maps.

The default 'settings' profile is set up to resolve whatever the first object in
'.definitions' is, and selects the config maps to merge from '.maps'. The
expander is a simple placeholder replacement (ie. no true recursive expansion)
with a few filters.

A second 'srgb-hex-names' profile is configured to use dotpath placeholder for a
list of tuple-like color swatch structures. Mapping by numeric references is
very terse and suited to cross-link different schema, so there may be more
(generic or specific) dotpath based profiles TBD.

The resolving is handed out to yq, to benefit from having YAML input without
installing ruamel.yaml as a direct dependency. This does add noticable
processing delay [TODO-3: add JSON path], but that is okay for configuration
tasks.
