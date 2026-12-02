#################################### TERMS OF USE ###########################################
# The following code is provided for demonstration purpose only, and should not be used      #
# without independent verification. Recorded Future makes no representations or warranties,  #
# express, implied, statutory, or otherwise, regarding any aspect of this code or of the     #
# information it may retrieve, and provides it both strictly “as-is” and without assuming    #
# responsibility for any information it may retrieve. Recorded Future shall not be liable    #
# for, and you assume all risk of using, the foregoing. By using this code, Customer         #
# represents that it is solely responsible for having all necessary licenses, permissions,   #
# rights, and/or consents to connect to third party APIs, and that it is solely responsible  #
# for having all necessary licenses, permissions, rights, and/or consents to any data        #
# accessed from any third party API.                                                         #
##############################################################################################

import csv
import sys
from urllib.parse import quote

from rich.console import Console
from rich.table import Table

from .constants import INTEL_CARD_BASE, PRETTY_IOC_DISPLAY_CAP

CSV_FIELDNAMES = [
    'IOC',
    'Risk Score',
    'Link Source',
    'Linked Entity ID',
    'Linked Entity Name',
    'Top Risk Rule',
]


def _intel_card_url(ioc) -> str:
    return f'{INTEL_CARD_BASE}/{quote(f"{ioc.id_}", safe="")}'


def pretty_print_links(console: Console, result: dict, enrichment: dict):
    if result.iocs():
        console.print('[bold]Linked IOCs[/bold]', style='dim')
        tbl = Table(show_header=True, box=None, padding=(0, 2, 0, 2), header_style='dim')
        tbl.add_column('IOC', style='bold cyan')
        tbl.add_column('Risk Score', style='bold', width=10)
        tbl.add_column('Link Source', style='dim')
        tbl.add_column('Top Risk Rule', style='dim')

        for iocs in result.iocs().values():
            for ioc in iocs[:PRETTY_IOC_DISPLAY_CAP]:
                ioc_intel_card = (
                    f'[underline][link={_intel_card_url(ioc)}]{ioc.name}[/link][/underline]'
                )
                e = enrichment.get(ioc.name)
                enriched = e and e.is_enriched and e.content
                top_risk_rule = (enriched and e.content.risk.rule.most_critical) or 'N/A'
                tbl.add_row(ioc_intel_card, str(ioc.risk_score), ioc.source.title(), top_risk_rule)
        console.print(tbl)
        console.print()

    if result.ttps():
        console.print('[bold]Linked TTPs[/bold]', style='dim')
        tbl = Table(show_header=True, box=None, padding=(0, 2, 0, 2), header_style='dim')
        tbl.add_column('TTP', style='bold cyan')
        tbl.add_column('TTP Name', style='bold')
        tbl.add_column('Link Source', style='dim')

        for ttp in result.ttps()[:PRETTY_IOC_DISPLAY_CAP]:
            tbl.add_row(
                f'[underline][link={_intel_card_url(ttp)}]{ttp.name}[/link][/underline]',
                ttp.display_name,
                ttp.source.title(),
            )

        console.print(tbl)
        console.print()

    if result.malwares():
        console.print('[bold]Linked Malware[/bold]', style='dim')
        tbl = Table(show_header=True, box=None, padding=(0, 2, 0, 2), header_style='dim')
        tbl.add_column('Malware', style='bold cyan')
        tbl.add_column('Link Source', style='dim')

        for malware in result.malwares()[:PRETTY_IOC_DISPLAY_CAP]:
            tbl.add_row(
                f'[underline][link={_intel_card_url(malware)}]{malware.name}[/link][/underline]',
                malware.source.title(),
            )
        console.print(tbl)
        console.print()

    if result.threat_actors():
        console.print('[bold]Linked Threat Actors[/bold]', style='dim')
        tbl = Table(show_header=True, box=None, padding=(0, 2, 0, 2), header_style='dim')
        tbl.add_column('Treat Actor', style='bold cyan')
        tbl.add_column('Link Source', style='dim')

        for ta in result.threat_actors()[:PRETTY_IOC_DISPLAY_CAP]:
            tbl.add_row(
                f'[underline][link={_intel_card_url(ta)}]{ta.name}[/link][/underline]',
                ta.source.title(),
            )
        console.print(tbl)
        console.print()


def csv_print_links(links: list, enrichment: dict):
    """Print the found links as a CSV file to the console."""
    writer = csv.DictWriter(sys.stdout, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()
    for result in links:
        for ioc_type in result.iocs().values():
            for ioc in ioc_type:
                e = enrichment.get(ioc.name)
                enriched = e and e.is_enriched and e.content
                top_risk_rule = (enriched and e.content.risk.rule.most_critical) or 'N/A'
                writer.writerow(
                    {
                        'IOC': ioc.name,
                        'Risk Score': ioc.risk_score,
                        'Link Source': ioc.source.title(),
                        'Linked Entity ID': result.entity.id_,
                        'Linked Entity Name': result.entity.name,
                        'Top Risk Rule': top_risk_rule,
                    }
                )
