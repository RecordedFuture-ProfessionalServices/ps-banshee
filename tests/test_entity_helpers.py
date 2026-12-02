#################################### TERMS OF USE ###########################################
# The following code is provided for demonstration purpose only, and should not be used      #
# without independent verification. Recorded Future makes no representations or warranties,  #
# express, implied, statutory, or otherwise, regarding any aspect of this code or of the     #
# information it may retrieve, and provides it both strictly "as-is" and without assuming    #
# responsibility for any information it may retrieve. Recorded Future shall not be liable    #
# for, and you assume all risk of using, the foregoing. By using this code, Customer         #
# represents that it is solely responsible for having all necessary licenses, permissions,   #
# rights, and/or consents to connect to third party APIs, and that it is solely responsible  #
# for having all necessary licenses, permissions, rights, and/or consents to any data        #
# accessed from any third party API.                                                         #
##############################################################################################
import csv
import io
from unittest.mock import MagicMock

import pytest

from banshee.entity_match.helpers import CSV_FIELDNAMES, csv_print_links


def _mock_links(ioc_name, risk_score, source):
    ioc = MagicMock(risk_score=risk_score, source=source)
    ioc.name = ioc_name
    result = MagicMock()
    result.entity.id_ = 'I60afZ'
    result.entity.name = 'Wannacry'
    result.iocs.return_value = {'ip': [ioc]}

    return result


def _mock_enrichment(rule='recentCncSite', is_enriched=True, has_content=True):
    enriched = MagicMock(is_enriched=is_enriched)
    enriched.content = MagicMock() if has_content else None
    if has_content:
        enriched.content.risk.rule.most_critical = rule

    return enriched


def capsys_csv_to_list(capsys):
    return list(csv.DictReader(io.StringIO(capsys.readouterr().out)))


def test_csv_no_links_prints_headers(capsys):
    csv_print_links([], {})
    captured = capsys.readouterr().out

    assert captured.strip() == ','.join(CSV_FIELDNAMES)


@pytest.mark.parametrize(
    ('enrichment', 'expected'),
    [
        ({'1.1.1.1': _mock_enrichment()}, 'recentCncSite'),
        ({'1.1.1.1': _mock_enrichment(is_enriched=False)}, 'N/A'),
        ({'1.1.1.1': _mock_enrichment(has_content=False)}, 'N/A'),
        ({}, 'N/A'),
    ],
    ids=['enriched', 'not_enriched', 'no_content', 'missing'],
)
def test_csv_print_rows_enrichment(capsys, enrichment, expected):
    csv_print_links(
        [_mock_links(ioc_name='1.1.1.1', risk_score=90, source='Technical')], enrichment=enrichment
    )
    assert capsys_csv_to_list(capsys)[0]['Top Risk Rule'] == expected
