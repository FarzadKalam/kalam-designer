"""Render real sidebar markup and account component with isolated sample data."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

repo = Path('D:/Kalamapp')
preview = repo / 'tmp/taze-attribution-review'
preview.mkdir(parents=True, exist_ok=True)
out = Path(__file__).resolve().parents[1] / 'previews/tenant-attribution'
out.mkdir(parents=True, exist_ok=True)
layout = (repo / 'components/Layout.tsx').read_text(encoding='utf-8')
start = layout.index('      <Sider ')
end = layout.index('      </Sider>', start) + len('      </Sider>')
sidebar = layout[start:end]
jsx = '''import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Layout as AntLayout, Button, App, ConfigProvider, theme } from 'antd';
import { LeftOutlined, RightOutlined } from '@ant-design/icons';
import SidebarMenu from '/components/layout/SidebarMenu';
import TazeSystemAttribution from '/components/common/TazeSystemAttribution';
import AccountStatusTab from '/pages/Settings/AccountStatusTab';
import '/initDayjs';
import '/index.css';
const { Sider } = AntLayout;
function Preview() {
  const params = new URLSearchParams(location.search);
  const isDarkMode = params.has('dark');
  const isMobile = innerWidth < 768;
  const [collapsed, setCollapsed] = useState(params.has('collapsed'));
  const brandShortName = 'شرکت نمونه';
  const toggleSidebar = () => setCollapsed(v => !v);
  const menuItems = Array.from({length: 24}, (_, i) => ({key: '/sample/' + i, label: ['داشبورد', 'مشتریان', 'پروژه‌ها', 'فروش', 'وظایف', 'تنظیمات'][i % 6]}));
  const selectedSidebarKey = '/sample/0';
  const sidebarAncestorKeys = [];
  const handleSidebarNavigate = () => {};
  document.documentElement.classList.toggle('dark', isDarkMode);
  return <ConfigProvider direction="rtl" theme={{algorithm: isDarkMode ? theme.darkAlgorithm : theme.defaultAlgorithm}}><App>
    <AntLayout style={{minHeight:'100vh'}}>
      {!params.has('account-only') && SIDEBAR}
      <main style={{padding:24, marginRight:params.has('account-only') ? 0 : collapsed && !isMobile ? 80 : 260, minWidth:0}}>
        <h1 className="mb-6 text-lg font-semibold dark:text-gray-100">تنظیمات حساب</h1>
        <AccountStatusTab />
      </main>
    </AntLayout>
  </App></ConfigProvider>;
}
createRoot(document.getElementById('root')).render(<Preview/>);
'''.replace('SIDEBAR', '(' + sidebar + ')')
(preview / 'index.html').write_text('<!doctype html><html dir="rtl" lang="fa"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><div id="root"></div><script type="module" src="./preview.jsx"></script></body></html>', encoding='utf-8')
(preview / 'preview.jsx').write_text(jsx, encoding='utf-8')
overview = {'is_saas_org': True, 'organization': {'status':'active'}, 'plan': {'title':'پلن حرفه‌ای'}, 'quotas': {'users_used': 4, 'users_included': 10}, 'access': {'modules': {}, 'features': {}}}
report = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        for label, query, width, height in [('expanded', '', 1440, 1000), ('collapsed-dark', '?collapsed&dark', 1440, 1000), ('mobile-sidebar', '', 390, 844), ('mobile-account', '?account-only', 390, 844)]:
            page = browser.new_page(viewport={'width':width, 'height':height}, reduced_motion='reduce')
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            def mock(route):
                name = route.request.url.split('?')[0].split('/')[-1]
                data = overview if name == 'get_current_saas_account_overview' else {'gb':.2, 'files':3} if name == 'get_current_saas_storage_usage' else []
                route.fulfill(status=200, json=data, headers={'Access-Control-Allow-Origin':'*'})
            page.route('**/rest/v1/**', mock)
            page.goto('http://127.0.0.1:5179/tmp/taze-attribution-review/index.html' + query, wait_until='domcontentloaded', timeout=120000)
            try:
                page.get_by_text('پلن حرفه‌ای', exact=True).wait_for(timeout=60000)
            except Exception:
                print(json.dumps({'errors': errors, 'body': page.locator('body').inner_text()[:2000]}, ensure_ascii=True), flush=True)
                page.screenshot(path=str(out / 'failed-preview.png'))
                raise
            links = page.locator('a[href="https://tazesystem.ir"]')
            assert links.count() == (1 if 'account-only' in query else 2)
            page.wait_for_function("[...document.querySelectorAll('img[src*=\"f01\"]')].every(i => i.complete && i.naturalWidth > 0)")
            if 'account-only' not in query:
                footer = page.locator('.app-main-sider a[href="https://tazesystem.ir"]')
                before = footer.bounding_box()
                page.locator('.app-main-sider .overflow-y-auto').evaluate('(e) => { e.scrollTop = e.scrollHeight; }')
                after = footer.bounding_box()
                assert before['y'] == after['y'] and after['y'] + after['height'] <= height, (label, before, after)
            page.screenshot(path=str(out / f'{label}.png'))
            assert not errors, errors
            report.append({'case':label, 'attribution_links': links.count(), 'errors':errors, 'sidebar_footer_fixed': 'account-only' not in query})
            page.close()
        browser.close()
    (out / 'validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))
finally:
    (preview / 'index.html').unlink(missing_ok=True)
    (preview / 'preview.jsx').unlink(missing_ok=True)
    preview.rmdir()
