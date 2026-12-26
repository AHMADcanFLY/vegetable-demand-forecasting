// The 8 vegetables in the order the app shows them, with short names a shopkeeper can read.
// The code is the same item_code as in the data.
export const VEGETABLES = [
  { code: 102900005116257, name: 'Eggplant' },
  { code: 102900011016701, name: 'Green pepper' },
  { code: 102900005115786, name: 'Zhuyecai', hint: 'water spinach' },
  { code: 102900005116714, name: 'Broccoli' },
  { code: 102900005115762, name: 'Amaranth', hint: 'leafy green' },
  { code: 102900005115823, name: 'Shanghaiqing', hint: 'bok choy' },
  { code: 102900005116899, name: 'Lotus root' },
  { code: 102900051010455, name: 'Huangbaicai', hint: 'Chinese cabbage' },
]

export const nameOf = (code) => VEGETABLES.find((v) => v.code === code).name
