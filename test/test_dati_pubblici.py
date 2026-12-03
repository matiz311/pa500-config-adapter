"""Controlli sui dati di prova pubblici; non certificano l'anonimato di export reali."""
import ast
import ipaddress
import pathlib
import re
import subprocess
import urllib.parse
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOC = tuple(ipaddress.ip_network(n) for n in ('192.0.2.0/24', '198.51.100.0/24', '203.0.113.0/24'))
PRIVATE = tuple(ipaddress.ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16'))
RESOLVERS = {'8.8.8.8', '8.8.4.4', '1.1.1.1', '1.0.0.1'}
IPV4 = re.compile(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])')
DOMAIN = re.compile(r'(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}')
DUMMY_SECRETS = {
    '$5$oldhash', '$5$newhash', '$5$netops', '$5$sintetico$hash',
    '$5$sintetico$pa540', '$5$sintetico$tel', '-AQ==encryptedsecret', '-AQ==ospfkey',
}


def inspect(root, schema=False):
    errors = []
    elements = list(root.iter())
    if schema:
        # La coppia pubblica contiene solo i casi minimi di routing e IKE.
        if len(elements) > 200:
            errors.append('schema non minimo')
        for dev in root.findall('devices/entry'):
            for network in dev.findall('network'):
                if any(c.tag not in {'interface', 'virtual-router', 'logical-router', 'ike'} for c in network):
                    errors.append('sezione di rete non ammessa nello schema')
            for vsys in dev.findall('vsys/entry'):
                if any(c.tag != 'import' for c in vsys):
                    errors.append('policy o oggetti non ammessi nello schema')
        if root.find('mgt-config') is not None or root.find('shared') is not None:
            errors.append('dati di management o shared nello schema')
    for el in elements:
        if 'uuid' in el.attrib:
            errors.append('UUID non ammesso')
        for value in [el.text or '', *el.attrib.values()]:
            value = value.strip()
            if not value:
                continue
            secret = el.tag in {'phash', 'password', 'secret', 'key', 'private-key'}
            if secret or value.startswith(('-AQ==', '$1$', '$5$', '$6$')):
                if value not in DUMMY_SECRETS or schema:
                    errors.append('segreto non fittizio o non ammesso')
            if '-----BEGIN ' in value:
                errors.append('materiale PEM non ammesso')
            for token in IPV4.findall(value):
                try:
                    ip = ipaddress.ip_address(token)
                except ValueError:
                    continue
                mask = el.tag in {'netmask', 'subnet-mask', 'wildcard-mask'}
                allowed = any(ip in n for n in DOC) or token == '0.0.0.0'
                if not schema:
                    allowed |= any(ip in n for n in PRIVATE) or token in RESOLVERS or ip.is_multicast or ip.is_loopback or ip.is_link_local or mask or token in {'255.255.255.255', '0.0.0.1', '0.0.0.2'}
                if not allowed:
                    errors.append('indirizzo fuori dai blocchi di prova ammessi')
            host = urllib.parse.urlsplit(value).hostname if value.startswith(('https://', 'http://')) else value.rsplit('@', 1)[-1].removeprefix('*.')
            for domain in [host] if host and DOMAIN.fullmatch(host) else []:
                if domain != 'localhost.localdomain' and not any(domain == n or domain.endswith('.' + n) for n in ('example.com', 'example.net', 'example.org')):
                    errors.append('dominio non riservato agli esempi')
    return sorted(set(errors))


def main():
    checked = 0
    failures = []
    paths = subprocess.check_output(['git', 'ls-files', '-z', '*.xml', 'test/*.py'], cwd=ROOT).decode().split('\0')
    for name in filter(None, paths):
        path = ROOT / name
        if path.resolve() == pathlib.Path(__file__).resolve():
            continue
        if path.suffix == '.xml':
            sources = [path.read_text(encoding='utf-8')]
        else:
            tree = ast.parse(path.read_text(encoding='utf-8'))
            sources = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)
                       and isinstance(n.value, str) and n.value.lstrip().startswith('<config')
                       and n.value.rstrip().endswith('</config>')]
        for text in sources:
            checked += 1
            try:
                errors = inspect(ET.fromstring(text), schema=name.startswith('test/schema/'))
            except ET.ParseError:
                errors = ['XML di prova non valido']
            if errors:
                # Riporta soltanto la categoria, mai il dato potenzialmente riservato.
                failures.append(name + ': ' + ', '.join(errors))
    # Verifica che il controllo rifiuti anche modifiche piccole, non solo export grandi.
    for xml in ('<config><ip-address>9.9.9.9</ip-address></config>',
                '<config><hostname>host.invalid</hostname></config>',
                '<config><phash>$6$non-fittizio</phash></config>',
                '<config><entry uuid="identificativo"/></config>',
                '<config><ip-address>192.168.1.1</ip-address></config>'):
        if not inspect(ET.fromstring(xml), schema=True):
            failures.append('controllo negativo non rilevato')
    if failures:
        raise SystemExit('\n'.join(failures))
    print(f'test_dati_pubblici: {checked} XML verificati; controlli negativi superati')


if __name__ == '__main__':
    main()
