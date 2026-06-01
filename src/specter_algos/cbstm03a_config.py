"""Hard-coded CBSTM03A field domains + stub-factory config, distilled
from research/programs/CBSTM03A.yaml. Self-contained so the math guru
does not need to drag in the parent project's YAML loader."""

FIELD_DOMAINS = {
    "WS-FL-DD": [
        "TRNXFILE",
        "XREFFILE",
        "CUSTFILE",
        "ACCTFILE",
        "READTRNX",
        "UNKNOWN"
    ],
    "END-OF-FILE": [
        "N",
        " "
    ],
    "XREF_CARD_NUM": [
        "4111111111111111",
        "5500000000000000",
        "340000000000000",
        "6011000000000000"
    ],
    "CUST_FIRST_NAME": [
        "JOHN",
        "JANE",
        "ABCDEFGHIJKLMNOPQRSTUVWXY",
        "",
        " "
    ],
    "CUST_LAST_NAME": [
        "DOE",
        "SMITH",
        "ZZZZZZZZZZZZZZZZZZZZZZZZZ",
        "",
        " "
    ],
    "CUST_MIDDLE_NAME": [
        "A",
        "Q",
        "MIDDLE",
        "",
        " "
    ],
    "CUST_ADDR_LINE_1": [
        "1 MAIN ST",
        "PO BOX 1",
        "",
        " "
    ],
    "CUST_ADDR_LINE_2": [
        "APT 1",
        "SUITE 200",
        "",
        " "
    ],
    "CUST_ADDR_LINE_3": [
        "FLOOR 3",
        "",
        " "
    ],
    "CUST_ADDR_STATE_CD": [
        "NY",
        "CA",
        "TX",
        "  ",
        "XX"
    ],
    "CUST_ADDR_COUNTRY": [
        "US",
        "CA",
        "MX",
        "  "
    ],
    "CUST_ADDR_ZIP": [
        "12345",
        "90210-1234",
        "M5V3A8",
        "     ",
        " "
    ],
    "WS_CARD_NUM": [
        "4111111111111111",
        "5500000000000000",
        "9999999999999999"
    ],
    "WS_TRAN_NUM": [
        "1",
        "999",
        "0"
    ],
    "WS_TRAN_REST": [
        "1",
        "12",
        "0"
    ],
    "TRNX_DESC": [
        "PURCHASE",
        "REFUND",
        "PAYMENT",
        "",
        " "
    ],
    "ST_NAME": [
        "JOHN DOE",
        "JANE SMITH",
        "",
        " "
    ],
    "ST_ADD3": [
        "NEW YORK NY US 12345",
        "",
        " "
    ],
    "RC_XREF": [
        "00",
        "04",
        "08"
    ],
    "RC_CUST": [
        "00",
        "04",
        "08"
    ],
    "RC_ACCT": [
        "00",
        "04",
        "08"
    ],
    "CR_CNT": [
        "0",
        "1",
        "2",
        "5"
    ],
    "WS_TRCT": [
        "0",
        "1",
        "2",
        "5"
    ],
    "N_ITERATIONS": [
        1,
        2,
        5
    ],
    "TERMINATOR_RC": [
        "10",
        "00",
        "08",
        "16"
    ],
    "OPEN_STATUS": [
        "00",
        "35",
        "39"
    ],
    "CLOSE_STATUS": [
        "00",
        "10",
        "30"
    ],
    "N_WRITES_PER_ITER": [
        0,
        1,
        12,
        50
    ],
    "WS_SAVE_CARD": [
        "A",
        "X",
        " ",
        ""
    ],
    "TRNX_CARD_NUM": [
        "A",
        "X",
        " ",
        ""
    ],
    "TR_JMP": [
        "0",
        "1",
        "2",
        "5"
    ],
    "WS-TRN-TBL-CNTR": [
        "X"
    ],
    "WS-TOTAL-AMT": [
        "0",
        "1"
    ],
    "CR-JMP": [
        "0",
        "1"
    ],
    "WS-M03B-DD": [
        "",
        "X"
    ],
    "WS-M03B-RC": [
        "00",
        "10"
    ],
    "WS-M03B-FLDT": [
        "",
        "X"
    ],
    "WS-M03B-CUST-ID": [
        "",
        "X"
    ],
    "WS-M03B-ACCT-ID": [
        "",
        "X"
    ],
    "WS-M03B-RECORD": [
        "",
        "X"
    ],
    "WS-TRNX-TABLE": [
        "X"
    ],
    "WS-CUST-NAME": [
        "",
        "X"
    ],
    "WS-CUST-ADDR-LINE-1": [
        "",
        "X"
    ],
    "WS-ACCT-CURR-BAL": [
        "0",
        "1"
    ],
    "WS-ACCT-CYCLE-DEBIT-AMT": [
        "0",
        "1"
    ],
    "WS-ACCT-CYCLE-CREDIT-AMT": [
        "0",
        "1"
    ],
    "WS-ACCT-CREDIT-LIMIT": [
        "0",
        "1"
    ],
    "WS-ACCT-CASH-LIMIT": [
        "0",
        "1"
    ],
    "BUMP-TIOT": [
        "0",
        "1"
    ],
    "TIO-LEN": [
        "0",
        "1"
    ],
    "TIOTNJOB": [
        "",
        "X"
    ],
    "TIOTJSTP": [
        "",
        "X"
    ],
    "TIOCDDNM": [
        "",
        "X"
    ],
    "M03B-READ": [
        "",
        "X"
    ],
    "M03B-WRITE": [
        "",
        "X"
    ],
    "M03B-OPEN": [
        "",
        "X"
    ],
    "M03B-CLOSE": [
        "",
        "X"
    ],
    "FD-STMTFILE-REC": [
        "",
        "X"
    ],
    "FD-HTMLFILE-REC": [
        "",
        "X"
    ],
    "FORCE-RC-9100": [
        "",
        "00",
        "04",
        "08"
    ],
    "FORCE-RC-9200": [
        "",
        "00",
        "04",
        "08"
    ],
    "FORCE-RC-9300": [
        "",
        "00",
        "04",
        "08"
    ],
    "FORCE-RC-9400": [
        "",
        "00",
        "04",
        "08"
    ],
    "DECK_TRUNCATE_AT": [
        0,
        20,
        30,
        40,
        50,
        60,
        80,
        100,
        120,
        150,
        180,
        220,
        280
    ],
    "WS_M03B_RC": [
        "00",
        "04"
    ],
    "WS_FL_DD": [
        "TRNXFILE",
        "XREFFILE",
        "CUSTFILE",
        "ACCTFILE",
        "READTRNX"
    ],
    "CR_JMP": [
        "0",
        "1",
        "2",
        "5"
    ]
}

SLOT_ROUTES = {
    "XREF_CARD_NUM": {
        "bucket": "xref",
        "cobol_field": "XREF-CARD-NUM"
    },
    "CUST_FIRST_NAME": {
        "bucket": "cust",
        "cobol_field": "CUST-FIRST-NAME"
    },
    "CUST_LAST_NAME": {
        "bucket": "cust",
        "cobol_field": "CUST-LAST-NAME"
    },
    "CUST_MIDDLE_NAME": {
        "bucket": "cust",
        "cobol_field": "CUST-MIDDLE-NAME"
    },
    "CUST_ADDR_LINE_1": {
        "bucket": "cust",
        "cobol_field": "CUST-ADDR-LINE-1"
    },
    "CUST_ADDR_LINE_2": {
        "bucket": "cust",
        "cobol_field": "CUST-ADDR-LINE-2"
    },
    "CUST_ADDR_LINE_3": {
        "bucket": "cust",
        "cobol_field": "CUST-ADDR-LINE-3"
    },
    "CUST_ADDR_STATE_CD": {
        "bucket": "cust",
        "cobol_field": "CUST-ADDR-STATE-CD"
    },
    "CUST_ADDR_COUNTRY": {
        "bucket": "cust",
        "cobol_field": "CUST-ADDR-COUNTRY-CD"
    },
    "CUST_ADDR_ZIP": {
        "bucket": "cust",
        "cobol_field": "CUST-ADDR-ZIP"
    },
    "WS_CARD_NUM": {
        "bucket": "acct",
        "cobol_field": "WS-CARD-NUM"
    },
    "WS_TRAN_NUM": {
        "bucket": "acct",
        "cobol_field": "WS-TRAN-NUM"
    },
    "WS_TRAN_REST": {
        "bucket": "acct",
        "cobol_field": "WS-TRAN-REST"
    },
    "TRNX_DESC": {
        "bucket": "acct",
        "cobol_field": "TRNX-DESC"
    },
    "ST_NAME": {
        "bucket": "acct",
        "cobol_field": "ST-NAME"
    },
    "ST_ADD3": {
        "bucket": "acct",
        "cobol_field": "ST-ADD3"
    },
    "CR_CNT": {
        "bucket": "xref",
        "cobol_field": "CR-CNT"
    },
    "WS_TRCT": {
        "bucket": "xref",
        "cobol_field": "WS-TRCT"
    },
    "WS_SAVE_CARD": {
        "bucket": "xref",
        "cobol_field": "WS-SAVE-CARD"
    },
    "TRNX_CARD_NUM": {
        "bucket": "xref",
        "cobol_field": "TRNX-CARD-NUM"
    },
    "TR_JMP": {
        "bucket": "xref",
        "cobol_field": "TR-JMP"
    },
    "WS_M03B_RC": {
        "bucket": "xref",
        "cobol_field": "WS-M03B-RC"
    },
    "WS_FL_DD": {
        "bucket": "xref",
        "cobol_field": "WS-FL-DD"
    },
    "CR_JMP": {
        "bucket": "xref",
        "cobol_field": "CR-JMP"
    }
}

READ_ORDER = [
    {
        "paragraph": "1000-XREFFILE-GET-NEXT",
        "stub_op": "CALL:CBSTM03B",
        "bucket": "xref"
    },
    {
        "paragraph": "2000-CUSTFILE-GET",
        "stub_op": "CALL:CBSTM03B",
        "bucket": "cust"
    },
    {
        "paragraph": "3000-ACCTFILE-GET",
        "stub_op": "CALL:CBSTM03B",
        "bucket": "acct"
    }
]
OPEN_OP = {"stub_op": "OPEN:STMT-FILE", "status_field": "STMT-FILE-STATUS"}
CLOSE_OP = {"stub_op": "CLOSE:STMT-FILE", "status_field": "STMT-FILE-STATUS"}
TERMINATOR = {"stub_op": "CALL:CBSTM03B", "rc_field": "WS-M03B-RC", "rc_value": "10"}
WRITES_PER_ITER_DEFAULT = 12
