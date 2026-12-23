"""Dashboard presentation. Raw HTML is reserved for trusted labels and escaped tokens."""

CSS = """<style>
[data-testid=stHeader]{background:transparent;height:2.5rem}
[data-testid=stMainBlockContainer]{max-width:1190px;padding-top:3.1rem;padding-bottom:3rem}
[data-testid=stSidebar]{background:#fff;border-right:1px solid #e2e9f1}
[data-testid=stSidebarUserContent]{padding-top:0!important}
[data-testid=stVerticalBlockBorderWrapper], [data-testid=stVerticalBlock][style*="border:"]{
 background:white;border-color:#dfe7ef!important;border-radius:17px!important}
[data-testid=stMetricValue]{font-weight:700;letter-spacing:-1px;color:#173553}
[data-testid=stSidebar] button[kind]{justify-content:flex-start;padding-left:14px;gap:10px}
[data-testid=stSidebar] button[kind] p{font-size:15px;font-weight:550}
[data-testid=stSidebar] button[kind=primary]{background:#087969;border-color:#087969}
[data-testid=stSidebar] button[kind=tertiary]:hover{background:#e3f6f1}
[data-testid=stMain] [class*="st-key-panel"]{
 background:#fff;border:1px solid #e0e7ef!important;border-radius:16px!important;
 box-shadow:0 3px 10px #19385605}
.brand{margin-bottom:14px}
h1{letter-spacing:-1.3px;font-size:2.15rem!important;padding:0 0 .3rem!important}
h3{font-size:1.15rem!important;letter-spacing:-.35px;padding:.2rem 0!important}
.brand{display:flex;align-items:center;gap:10px;font-weight:750;letter-spacing:-.8px;font-size:21px}
.mark{border-radius:12px;padding:5px 11px;background:#087969;color:white;font-size:22px}
.eyebrow{font-size:11px;font-weight:750;letter-spacing:1.6px;color:#087969;margin-bottom:6px}
.sub{font-size:15px;color:#536783;margin:0 0 9px}
.pill{display:inline-block;border-radius:7px;font-size:14px;font-weight:600;color:#09665b;
 background:#e3f6f1;padding:5px 10px;margin:0 5px 6px 0}
.pill.gap{color:#984905;background:#fff0db}
.pill.base{color:#3f589d;background:#edf1fc}
hr{margin:.45rem 0!important}
</style>"""
