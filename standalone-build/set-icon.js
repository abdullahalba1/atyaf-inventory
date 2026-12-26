// Set icon + version metadata on built exe files using resedit (pure JS, no wine).
const fs = require('fs');
const path = require('path');
const { NtExecutable, NtExecutableResource, Resource, Data } = require('resedit');

const ICO = path.resolve(__dirname, 'app.ico');
const DIST = path.resolve(__dirname, 'dist');
const PRODUCT = 'نقاط بيع دار أطياف';
const COMPANY = 'دار أطياف';
const VERSION = require('./package.json').version;

function targets(dir) {
  const out = [];
  if (!fs.existsSync(dir)) return out;
  for (const name of fs.readdirSync(dir)) {
    const p = path.join(dir, name);
    const st = fs.statSync(p);
    if (st.isDirectory()) out.push(...targets(p));
    else if (name.toLowerCase().endsWith('.exe')) out.push(p);
  }
  return out;
}

function brand(file) {
  const buf = fs.readFileSync(file);
  const exe = NtExecutable.from(buf);
  const res = NtExecutableResource.from(exe);

  // ICON
  const icoBuf = fs.readFileSync(ICO);
  const icoFile = Data.IconFile.from(icoBuf);
  Resource.IconGroupEntry.replaceIconsForResource(res.entries, 1, 1033, icoFile.icons.map(i => i.data));

  // VERSION INFO
  const vi = Resource.VersionInfo.fromEntries(res.entries)[0] || Resource.VersionInfo.createEmpty();
  const [maj, min, patch] = VERSION.split('.').map(n => parseInt(n, 10) || 0);
  vi.setFileVersion(maj, min, patch, 0);
  vi.setProductVersion(maj, min, patch, 0);
  vi.setStringValues(
    { lang: 1033, codepage: 1200 },
    {
      CompanyName: COMPANY,
      FileDescription: PRODUCT,
      FileVersion: VERSION,
      InternalName: PRODUCT,
      LegalCopyright: `Copyright © 2026 ${COMPANY}`,
      OriginalFilename: path.basename(file),
      ProductName: PRODUCT,
      ProductVersion: VERSION
    }
  );
  vi.outputToResourceEntries(res.entries);

  res.outputResource(exe);
  fs.writeFileSync(file, Buffer.from(exe.generate()));
  console.log(`branded: ${file}`);
}

const files = targets(DIST);
if (!files.length) { console.error('no exe files'); process.exit(1); }
files.forEach(brand);
