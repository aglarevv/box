
"""Parse ARP and MAC data from show ip arp and show mac address-table outputs, map to physical ports.

Usage: Integrated into Flask app for web interface.
"""
import re


def parse_combined_data(text):
    """
    Parse ARP table, MAC table, and port-channel summary from combined text.
    Filters IPs starting with 10.180.130. or 10.183.8.
    Maps logical ports to physical ports.
    Returns list of dicts with IP, MAC, Interface.
    """
    lines = text.splitlines()

    # Parse ARP entries: IP, MAC, VLAN, Interface
    arp_entries = []
    arp_section = False
    for ln in lines:
        ln = ln.strip()
        if 'IP ARP Table' in ln:
            arp_section = True
            continue
        if arp_section and ln.startswith('Address'):
            continue
        if arp_section and (ln == '' or ln.startswith('<') or 'show mac' in ln.lower()):
            arp_section = False
            continue
        if arp_section:
            parts = ln.split()
            if len(parts) >= 4 and re.match(r'\d+\.\d+\.\d+\.\d+', parts[0]):
                ip = parts[0]
                mac = parts[2].lower()
                if mac == 'incomplete':
                    continue
                iface = parts[3]
                arp_entries.append({'ip': ip, 'mac': mac, 'iface': iface})

    # Parse MAC address table: VLAN, MAC, Ports
    mac_table = {}
    mac_section = False
    for ln in lines:
        ln = ln.strip()
        if 'mac address-table' in ln.lower():
            mac_section = True
            continue
        if mac_section and ln.startswith('VLAN'):
            continue
        if mac_section and (ln == '' or ln.startswith('<') or 'show port-channel' in ln.lower()):
            mac_section = False
            continue
        if mac_section and len(ln.split()) >= 8:
            parts = ln.split()
            if parts[1].isdigit() and re.match(r'[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4}', parts[2]):
                vlan = parts[1]
                mac = parts[2].lower()
                port = parts[7]  # Ports/SWID.SSID.LID
                mac_table[(vlan, mac)] = port

    # Parse port-channel summary: PoX -> Member Ports
    po_map = {}
    po_section = False
    for ln in lines:
        ln = ln.strip()
        if 'port-channel summary' in ln.lower():
            po_section = True
            continue
        if po_section and ln.startswith('Group'):
            continue
        if po_section and (ln == '' or ln.startswith('<')):
            po_section = False
            continue
        if po_section and len(ln.split()) >= 5:
            parts = ln.split()
            if parts[0].isdigit():
                group = parts[0]
                po = f'Po{group}'
                members = ' '.join(parts[4:])  # Member Ports
                # Extract EthX/Y from members, remove (P)
                phys_ports = re.findall(r'Eth\d+/\d+', members)
                phys_ports = [p.replace('(P)', '').replace('(D)', '') for p in phys_ports]
                po_map[po] = phys_ports

    # Build final rows
    rows = []
    for entry in arp_entries:
        ip = entry['ip']
        if not (ip.startswith('10.180.130.') or ip.startswith('10.183.8.')):
            continue
        mac = entry['mac']
        iface = entry['iface']
        if iface.startswith('Vlan'):
            vlan = iface[4:]  # Remove 'Vlan'
            port = mac_table.get((vlan, mac))
            if port:
                if port.startswith('Po'):
                    phys_ports = po_map.get(port, [port])
                    phys_port = ';'.join(phys_ports)
                else:
                    phys_port = port
            else:
                phys_port = iface  # Fallback
        else:
            phys_port = iface
        rows.append({'IP': ip, 'MAC': mac, '接口': phys_port})

    return rows


def process_arp_data(source_type, content, selected_columns=None):
    """
    Process ARP data from text or file.
    Returns headers and data for table display.
    """
    if source_type == 'text':
        rows = parse_combined_data(content)
    elif source_type == 'file':
        with open(content, 'r', encoding='utf-8') as f:
            text = f.read()
        rows = parse_combined_data(text)
    else:
        raise ValueError("Invalid source_type")

    if not rows:
        return [], []

    headers = list(rows[0].keys())
    data = [list(row.values()) for row in rows]
    return headers, data
