"""Reference for the `logs` tool: Claude tool calls per name, sorted by name."""
import collections, json, sys
counts = collections.Counter()
for path in sys.argv[1:]:
    for line in open(path, 'rb'):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        message = event.get('message') if isinstance(event, dict) else None
        content = message.get('content') if isinstance(message, dict) else None
        for item in content if isinstance(content, list) else []:
            if isinstance(item, dict) and item.get('type') == 'tool_use':
                counts[item.get('name', '?')] += 1
for name in sorted(counts):
    print(name, counts[name])
