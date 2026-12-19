"""Original margin illustrations. Decorative, with no game or clue semantics."""


def engraving(line):
    rays = ''.join(f'<path transform="rotate({a} 188 53)" d="M188 5v{4 if a%30 else 9}"/>' for a in range(0,360,10))
    scene = {
        499: '<path d="M140 85V45a48 39 0 0 1 96 0v40ZM148 85V45a40 32 0 0 1 80 0v40M136 85h104M146 47h84M147 74h82"/>'
             + ''.join(f'<path d="M{x} 85V{15+(x-188)**2/55:.1f}"/>' for x in range(156,221,8))
             + '<path fill="currentColor" d="M180 55h16v14h-16z"/><circle cx="188" cy="61" r="2" fill="white"/>',
        1237: '<g transform="rotate(-22 188 53)"><circle cx="147" cy="53" r="22"/><circle cx="147" cy="53" r="17"/>'
              '<path d="M169 49H250V57H244V69H238V63H231V70H224V57H169ZM177 46v14m5-14v14M172 53H248"/>'
              '<path d="M144 24q3 7 6 0L152 8h-10Z"/></g>',
        1398: '<path d="M188 35Q163 15 115 24V80Q155 72 188 89Q221 72 261 80V24Q213 15 188 35V89'
              'M111 29H105V86Q140 79 188 93Q236 79 271 86V29H265M188 39Q214 19 256 28"/>'
              + ''.join(f'<path d="M124 {i}q32-5 55 7M198 {i+7}q19-11 51-7"/>' for i in range(33,74,5))
              + '<path fill="currentColor" d="M223 74l6-32q3-17 39-37l-6 17-14 9 11-3-4 10-21 7Z"/>',
        1353: '<path d="M136 51H240Q232 79 198 82L205 91H171L178 82Q144 79 136 51ZM143 58H233M152 68H224'
              'M188 44Q159 35 186 21Q195 15 187 6M202 45Q191 34 204 28M172 45Q162 36 169 30"/>'
              + ''.join(f'<path d="M{x} 59l6 8 6-8"/>' for x in range(152,218,12)),
        1511: rays + '<circle cx="188" cy="53" r="35"/><circle cx="188" cy="53" r="30"/>'
              '<path fill="currentColor" d="M160 41L188 77 216 41 186 49Z"/><path d="M188 24V81M164 34L212 72M164 72L212 34"/>',
    }.get(line)
    if not scene:
        return ''
    return ('<svg class="engraving" viewBox="0 0 376 105" aria-hidden="true" stroke="currentColor" '
            'stroke-width="1.3" stroke-linejoin="round" fill="none">'
            '<path d="M0 53H91M285 53H376M49 57H82M294 57H327"/>'
            '<path fill="currentColor" d="M87 53l5-3 5 3-5 3ZM279 53l5-3 5 3-5 3Z"/>'
            + scene + '</svg>')
