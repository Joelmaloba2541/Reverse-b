from pathlib import Path
p = Path(r"D:\Softwares\Reverse-b\frontend\src\components\Navbar.jsx")
s = p.read_text(encoding="utf-8")
old = """  const secondary = [
    { to: '/sponsor', label: t('sponsorDashboard'), icon: Store },
    { to: '/isp', label: t('ispDashboard'), icon: Wifi },
    { to: '/support', label: t('support'), icon: LifeBuoy },
    { to: '/privacy', label: t('privacy'), icon: ShieldCheck },
    { href: '/lite/', label: t('lite'), icon: Gauge },
  ]"""
new = """  const secondary = [
    { to: '/sponsor', label: t('sponsorDashboard'), icon: Store },
    { to: '/isp', label: t('ispDashboard'), icon: Wifi },
    { to: '/support', label: t('support'), icon: LifeBuoy },
    { to: '/privacy', label: t('privacy'), icon: ShieldCheck },
    { to: '/proposal', label: 'Safaricom Proposal', icon: FileText },
    { href: '/lite/', label: t('lite'), icon: Gauge },
  ]"""
if old not in s:
    print('NOT FOUND')
    raise SystemExit(1)
s = s.replace(old, new)
if "FileText," not in s:
    s = s.replace("  Wifi,\n  X,\n} from 'lucide-react'", "  Wifi,\n  X,\n  FileText,\n} from 'lucide-react'", 1)
p.write_text(s, encoding="utf-8")
print("ok")
