const getFontSize = (textLength) => {
  const smallSize = 10
  const mediumSize = 15
  const largeSize = 20

  const largeFontSize = 12
  const mediumFontSize = 8
  const smallFontSize = 6

  if (textLength >= largeSize) {
    fontSize = smallFontSize
  }
  else if (textLength >= mediumSize) {
    fontSize = mediumFontSize
  }
  else {
    fontSize = largeFontSize
  }

  return `${fontSize}vw`

}

const boxes = document.querySelectorAll('.md-schedeus-div__title span')

boxes.forEach(box => {
  box.style.fontSize = getFontSize(box.textContent.length)
})

