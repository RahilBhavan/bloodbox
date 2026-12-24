CHECKS = [a + ['-F', 'a', f] for a in ([], ['-c'], ['-v'], ['-n']) for f in TEXT]
BENCH = [['-F', 'needle', '{text}'], ['-c', '-F', 'needle', '{text}']]
