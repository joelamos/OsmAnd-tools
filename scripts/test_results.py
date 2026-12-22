"""test_results.py <folder with JUnit XML>: Gradle ignores failed tests in this project, so list them from the reports."""
import glob
import sys
import xml.etree.ElementTree as ET

tests = failed = skipped = 0
for p in sorted(glob.glob(sys.argv[1] + '/*.xml')):
    for c in ET.parse(p).getroot().findall('testcase'):
        tests += 1
        skipped += c.find('skipped') is not None
        bad = c.find('failure') if c.find('failure') is not None else c.find('error')
        if bad is not None:
            failed += 1
            print('FAILED', c.get('classname').split('.')[-1], c.get('name'), (bad.get('message') or bad.text or '').split('\n')[0][:160])
print(tests, 'tests,', failed, 'failed,', skipped, 'skipped')
