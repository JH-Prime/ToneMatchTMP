// Developer-only generator. Run with Node and sharp from the repository root.
// Columns are idle and active. Each 64px row holds a pixel-exact pair from 18 through 64.
const sharp = require('sharp');
const path = require('node:path');
const side = 64;
async function render(size, active) {
  const edge = '#62c8ac';
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="${size*8}" height="${size*8}">
    <path d="M12 2.3C16.6 2.3 22.3 3.7 21.3 8.3C20.4 12.7 15.1 21.7 12 21.7C8.9 21.7 3.6 12.7 2.7 8.3C1.7 3.7 7.4 2.3 12 2.3Z"
          fill="${active?'#62e6bc':'#284c4b'}" stroke="${active?'#62e6bc':edge}" stroke-width="1.3"/>
    <g transform="translate(0 -1.25)" color="${active?'#0d1b24':'#b7f8e6'}">
      <path d="M9.12 9.22C9.25 7.52 10.52 6.48 12.16 6.48C13.86 6.48 15.06 7.48 15.06 9.06C15.06 10.6 13.87 11.32 12.94 11.98C12.07 12.56 11.98 13.18 11.98 13.91"
            fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      <circle cx="11.99" cy="17.2" r="1.21" fill="currentColor"/>
    </g>
  </svg>`;
  return sharp(Buffer.from(svg)).resize(size,size,{kernel:'lanczos3'}).png().toBuffer();
}
async function main() {
  const layers=[];
  for (let size=18;size<=side;size++) {
    for (let mode=0;mode<2;mode++) {
      layers.push({ input:await render(size, mode), left:mode*side, top:(size-18)*side });
    }
  }
  const output=path.resolve(__dirname,'../../resources/help_pick.png');
  const info=await sharp({create:{width:side*2,height:side*47,channels:4,background:'#00000000'}})
      .composite(layers).png({compressionLevel:9}).toFile(output);
  console.log('Help icons',info.width,info.height,info.size);
}
main().catch(error=>{console.error(error);process.exitCode=1;});
