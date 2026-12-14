// 剑与魔法定制 SVG 图标体系（零 emoji、全 currentColor/CSS 变量驱动）

interface IconProps {
  size?: number
  className?: string
}

export function D20Icon({ size = 18, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <polygon
        points="12,2 21,7.2 21,16.8 12,22 3,16.8 3,7.2"
        stroke="currentColor"
        strokeWidth="1.6"
        fill="currentColor"
        fillOpacity="0.08"
      />
      <polygon points="12,5.8 18,15.4 6,15.4" stroke="currentColor" strokeWidth="1.25" fill="none" />
      <path
        d="M12 2V5.8M21 7.2L18 15.4M3 7.2L6 15.4M12 22L18 15.4M12 22L6 15.4M21 16.8L18 15.4M3 16.8L6 15.4"
        stroke="currentColor"
        strokeWidth="1"
        opacity="0.7"
      />
    </svg>
  )
}

export function IconSword({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M19.5 4.5L14 5.5L5.5 14L10 18.5L18.5 10L19.5 4.5Z" stroke="currentColor" strokeWidth="1.7" strokeLinejoin="round" />
      <path d="M8 12L12 16M4.5 19.5L8 16" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  )
}

export function IconShield({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 3L19.5 6.2V11.8C19.5 16.4 16.2 19.8 12 21.5C7.8 19.8 4.5 16.4 4.5 11.8V6.2L12 3Z"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinejoin="round"
        fill="currentColor"
        fillOpacity="0.08"
      />
    </svg>
  )
}

export function IconFlame({ size = 14, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12.5 3C14.8 6.5 18.5 8.8 18.5 13.8C18.5 17.8 15.6 21 12 21C8.4 21 5.5 17.8 5.5 13.8C5.5 10.6 7.5 8.5 9.3 6.8C9 9.2 10.2 10.8 11.8 11C11.2 8.2 11.4 5.5 12.5 3Z"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinejoin="round"
      />
    </svg>
  )
}

export function IconMoon({ size = 14, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M19.2 14.8A7.6 7.6 0 0 1 9.2 4.8A7.8 7.8 0 1 0 19.2 14.8Z"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinejoin="round"
      />
    </svg>
  )
}

export function IconSparkle({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 3L14.4 9.6L21 12L14.4 14.4L12 21L9.6 14.4L3 12L9.6 9.6L12 3Z"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinejoin="round"
      />
    </svg>
  )
}

export function IconScroll({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M6.5 4.5H17.5C18.9 4.5 20 5.6 20 7V17C20 18.4 18.9 19.5 17.5 19.5H6.5C5.1 19.5 4 18.4 4 17V7C4 5.6 5.1 4.5 6.5 4.5Z" stroke="currentColor" strokeWidth="1.6" />
      <path d="M8 9H16M8 12.5H16M8 16H12.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
    </svg>
  )
}

export function IconPack({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M6 9.5C6 7 8 5.5 12 5.5C16 5.5 18 7 18 9.5V18.5C18 19.6 17.1 20.5 16 20.5H8C6.9 20.5 6 19.6 6 18.5V9.5Z" stroke="currentColor" strokeWidth="1.6" />
      <path d="M9.5 5.5V4.5C9.5 3.4 10.6 2.5 12 2.5C13.4 2.5 14.5 3.4 14.5 4.5V5.5M6 12.5H18M10 12.5V15H14V12.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export function IconHeart({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 20.2C12 20.2 4.2 15.2 4.2 9.5C4.2 6.8 6.3 4.8 8.8 4.8C10.3 4.8 11.4 5.5 12 6.6C12.6 5.5 13.7 4.8 15.2 4.8C17.7 4.8 19.8 6.8 19.8 9.5C19.8 15.2 12 20.2 12 20.2Z"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinejoin="round"
        fill="currentColor"
        fillOpacity="0.16"
      />
    </svg>
  )
}

export function IconStar({ size = 14, filled = false, className }: IconProps & { filled?: boolean }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 3.2L14.7 8.7L20.8 9.6L16.4 13.9L17.4 20L12 17.1L6.6 20L7.6 13.9L3.2 9.6L9.3 8.7L12 3.2Z"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinejoin="round"
        fill={filled ? 'currentColor' : 'none'}
      />
    </svg>
  )
}

export function IconBolt({ size = 14, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M13.5 2.5L5.5 13.2H11.5L10.5 21.5L18.5 10.8H12.5L13.5 2.5Z" stroke="currentColor" strokeWidth="1.7" strokeLinejoin="round" />
    </svg>
  )
}

export function IconCard({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <rect x="4" y="3.5" width="16" height="17" rx="2" stroke="currentColor" strokeWidth="1.6" />
      <path d="M8 8.5H16M8 12.5H14M8 16H11.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
    </svg>
  )
}

export function IconAlert({ size = 14, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M12 3.5L21 19.5H3L12 3.5Z" stroke="currentColor" strokeWidth="1.7" strokeLinejoin="round" />
      <path d="M12 9.5V13.8M12 16.8H12.01" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  )
}

export function IconCheck({ size = 14, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M5 12.5L9.8 17.2L19 7.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export function IconClock({ size = 14, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <circle cx="12" cy="12" r="8.5" stroke="currentColor" strokeWidth="1.6" />
      <path d="M12 7.5V12.2L15.2 14" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export function IconHammer({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M14.5 4.5L19.5 9.5L16.5 12.5L11.5 7.5L14.5 4.5Z" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
      <path d="M13 9L5 17L7 19L15 11" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export function IconCompass({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <circle cx="12" cy="12" r="8.5" stroke="currentColor" strokeWidth="1.6" />
      <polygon points="15.6,8.4 13.4,13.4 8.4,15.6 10.6,10.6" stroke="currentColor" strokeWidth="1.4" fill="currentColor" fillOpacity="0.16" />
    </svg>
  )
}

export function IconBook({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M4.5 5.5C6.5 4.6 9.5 4.6 12 6C14.5 4.6 17.5 4.6 19.5 5.5V18.5C17.5 17.6 14.5 17.6 12 19C9.5 17.6 6.5 17.6 4.5 18.5V5.5Z" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
      <path d="M12 6V19" stroke="currentColor" strokeWidth="1.5" />
    </svg>
  )
}

export function IconChevron({ size = 14, dir = 'down', className }: IconProps & { dir?: 'down' | 'right' | 'up' | 'left' }) {
  const rot = dir === 'right' ? -90 : dir === 'up' ? 180 : dir === 'left' ? 90 : 0
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      className={className}
      style={rot ? { transform: `rotate(${rot}deg)` } : undefined}
      aria-hidden="true"
    >
      <path d="M6.5 9.5L12 15L17.5 9.5" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export function IconUsers({ size = 16, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <circle cx="9.5" cy="8.5" r="3.2" stroke="currentColor" strokeWidth="1.6" />
      <path d="M3.8 19C4.4 15.8 6.8 14 9.5 14C12.2 14 14.6 15.8 15.2 19" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
      <circle cx="16.5" cy="9.5" r="2.4" stroke="currentColor" strokeWidth="1.5" />
      <path d="M16.2 14.2C18.3 14.4 19.9 15.9 20.4 18.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
    </svg>
  )
}

export function IconRefresh({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M19.5 12A7.5 7.5 0 1 1 17.2 6.6" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" />
      <path d="M17.5 3.5V7H14" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export function IconClose({ size = 15, className }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M6.5 6.5L17.5 17.5M17.5 6.5L6.5 17.5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  )
}

/** D&D Beyond 尖盾 AC 徽记（全部颜色继承 CSS 变量，零内联色值） */
export function ShieldAcBadge({
  ac,
  formula,
  arcane,
}: {
  ac: number
  formula: string
  arcane?: boolean
}) {
  return (
    <div className={`ddb-ac-shield ${arcane ? 'arcane' : ''}`} title={`护甲等级公式：${formula}`}>
      <svg className="shield-svg" viewBox="0 0 92 104" fill="none" aria-hidden="true">
        <path
          className="shield-outer"
          d="M46 4 L84 16 V50 C84 75 66 90 46 100 C26 90 8 75 8 50 V16 Z"
          strokeWidth="2.4"
        />
        <path
          className="shield-inner-line"
          d="M46 11 L77 21 V49 C77 70 62 83 46 92 C30 83 15 70 15 49 V21 Z"
          fill="none"
          strokeWidth="1"
        />
      </svg>
      <div className="shield-inner">
        <span className="shield-kicker">护甲 AC</span>
        <b className="shield-val">{ac}</b>
      </div>
    </div>
  )
}

/** 按职业名称动态匹配剑与魔法职业纹章（全部通过 currentColor 着色） */
export function ClassCrest({ classNameCn, size = 32 }: { classNameCn?: string; size?: number }) {
  const n = classNameCn ?? ''
  let path = (
    <>
      <path d="M16 3L19 10L26 11L20.5 15.5L22 23L16 19.2L10 23L11.5 15.5L6 11L13 10Z" stroke="currentColor" strokeWidth="1.6" fill="currentColor" fillOpacity="0.12" />
      <path d="M16 6V26" stroke="currentColor" strokeWidth="1.4" />
    </>
  )
  if (/战士|骑士/.test(n)) {
    path = (
      <>
        <path d="M7 25L24 8M20 7L25 7L25 12" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M10 18L14 22M6 26L9 23" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
        <path d="M25 25L8 8" stroke="currentColor" strokeWidth="1.4" opacity="0.5" strokeLinecap="round" />
      </>
    )
  } else if (/圣武士/.test(n)) {
    path = (
      <>
        <path d="M16 4L26 8V16C26 22 21.5 26 16 28.5C10.5 26 6 22 6 16V8Z" stroke="currentColor" strokeWidth="1.7" fill="currentColor" fillOpacity="0.12" />
        <path d="M16 8V24M11 14H21" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      </>
    )
  } else if (/牧师/.test(n)) {
    path = (
      <>
        <circle cx="16" cy="16" r="5.5" stroke="currentColor" strokeWidth="1.7" fill="currentColor" fillOpacity="0.16" />
        <path d="M16 3V8M16 24V29M3 16H8M24 16H29M6.8 6.8L10.4 10.4M21.6 21.6L25.2 25.2M25.2 6.8L21.6 10.4M10.4 21.6L6.8 25.2" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
      </>
    )
  } else if (/术士/.test(n)) {
    path = (
      <>
        <path d="M16 4C19 9 24 11.5 24 18C24 23 20.5 27 16 27C11.5 27 8 23 8 18C8 14 11 11 13 9C12.5 12 14 14 16 14C15 10.5 15 7.5 16 4Z" stroke="currentColor" strokeWidth="1.7" fill="currentColor" fillOpacity="0.16" strokeLinejoin="round" />
        <path d="M16 18C18 19.5 18.5 22 16 24C13.5 22 14 19.5 16 18Z" fill="currentColor" />
      </>
    )
  } else if (/法师/.test(n)) {
    path = (
      <>
        <polygon points="16,3 19.2,12.8 29,16 19.2,19.2 16,29 12.8,19.2 3,16 12.8,12.8" stroke="currentColor" strokeWidth="1.6" fill="currentColor" fillOpacity="0.16" />
        <circle cx="16" cy="16" r="2.6" fill="currentColor" />
      </>
    )
  } else if (/魔契师/.test(n)) {
    path = (
      <>
        <path d="M3 16C6.5 9.8 11 7.5 16 7.5C21 7.5 25.5 9.8 29 16C25.5 22.2 21 24.5 16 24.5C11 24.5 6.5 22.2 3 16Z" stroke="currentColor" strokeWidth="1.7" fill="currentColor" fillOpacity="0.14" />
        <ellipse cx="16" cy="16" rx="2.4" ry="5.2" fill="currentColor" />
      </>
    )
  } else if (/游荡者/.test(n)) {
    path = (
      <>
        <path d="M7 25L24 7L22 14L12 24Z" stroke="currentColor" strokeWidth="1.6" fill="currentColor" fillOpacity="0.14" strokeLinejoin="round" />
        <path d="M25 25L8 7" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" opacity="0.65" />
      </>
    )
  } else if (/野蛮人/.test(n)) {
    path = (
      <>
        <path d="M16 4V28" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
        <path d="M16 8C21 6 26 7 27 12C26 17 21 18 16 16C11 18 6 17 5 12C6 7 11 6 16 8Z" stroke="currentColor" strokeWidth="1.6" fill="currentColor" fillOpacity="0.16" />
      </>
    )
  } else if (/德鲁伊/.test(n)) {
    path = (
      <>
        <path d="M23 7C14 7 7 13 7 24C18 24 24 17 23 7Z" stroke="currentColor" strokeWidth="1.7" fill="currentColor" fillOpacity="0.16" />
        <path d="M7 24C11 19 15 15 21 10" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
      </>
    )
  } else if (/游侠/.test(n)) {
    path = (
      <>
        <path d="M9 5C18 8 22 16 18 27" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
        <path d="M9 5L18 27" stroke="currentColor" strokeWidth="1.1" opacity="0.55" />
        <path d="M6 21L26 9M22 8L26 9L25 13" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
      </>
    )
  } else if (/吟游诗人/.test(n)) {
    path = (
      <>
        <path d="M9 24C9 14 11 7 16 6C21 7 23 14 23 24Z" stroke="currentColor" strokeWidth="1.7" fill="currentColor" fillOpacity="0.14" />
        <path d="M13 8V24M16 7V24M19 8V24M8 24H24" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
      </>
    )
  } else if (/武僧/.test(n)) {
    path = (
      <>
        <circle cx="16" cy="16" r="10.5" stroke="currentColor" strokeWidth="1.6" fill="currentColor" fillOpacity="0.1" />
        <path d="M16 5.5A5.25 5.25 0 0 1 16 16A5.25 5.25 0 0 0 16 26.5" stroke="currentColor" strokeWidth="1.5" />
        <circle cx="16" cy="10.8" r="1.6" fill="currentColor" />
        <circle cx="16" cy="21.2" r="1.6" stroke="currentColor" strokeWidth="1.4" />
      </>
    )
  }

  return (
    <div className="class-crest" title={classNameCn || '冒险者'}>
      <svg width={size} height={size} viewBox="0 0 32 32" fill="none" aria-hidden="true">
        {path}
      </svg>
    </div>
  )
}

/** 魔法晶石法术位图标（蓝宝石菱晶 / 炽铜魔契秘印，零硬编码色值） */
export function ManaCrystal({
  spent,
  pact,
  onClick,
  label,
}: {
  spent: boolean
  pact?: boolean
  onClick: () => void
  label: string
}) {
  return (
    <button
      type="button"
      className={`mana-crystal ${spent ? 'spent' : 'charged'} ${pact ? 'pact' : ''}`}
      onClick={onClick}
      aria-label={label}
      title={`${label}（${spent ? '已消耗，点击恢复' : '可用，点击消耗'}）`}
    >
      <svg width="16" height="18" viewBox="0 0 16 18" fill="none" aria-hidden="true">
        {pact ? (
          <>
            <circle
              cx="8"
              cy="9"
              r="6"
              stroke="currentColor"
              strokeWidth="1.5"
              fill={spent ? 'none' : 'currentColor'}
              fillOpacity={spent ? 0 : 0.78}
            />
            {!spent && <circle cx="8" cy="9" r="2.2" className="mana-core" />}
          </>
        ) : (
          <>
            <polygon
              points="8,1.4 14.2,9 8,16.6 1.8,9"
              stroke="currentColor"
              strokeWidth="1.5"
              fill={spent ? 'none' : 'currentColor'}
              fillOpacity={spent ? 0 : 0.8}
            />
            {!spent && <polygon points="8,4.4 10.8,9 8,11.2 5.2,9" className="mana-core" />}
          </>
        )}
      </svg>
    </button>
  )
}

export function FlourishDivider() {
  return (
    <div className="flourish-divider" aria-hidden="true">
      <span className="flourish-line" />
      <svg width="24" height="12" viewBox="0 0 24 12" fill="none">
        <path d="M1 6H7M17 6H23" stroke="currentColor" strokeWidth="1" opacity="0.55" />
        <polygon points="12,1.5 16.5,6 12,10.5 7.5,6" stroke="currentColor" strokeWidth="1.2" fill="currentColor" fillOpacity="0.22" />
        <circle cx="12" cy="6" r="1.4" fill="currentColor" />
      </svg>
      <span className="flourish-line" />
    </div>
  )
}

/** 典藏羊皮书卷四角烫金暗纹装饰 */
export function FolioCorners() {
  return (
    <div className="folio-corners" aria-hidden="true">
      {(['tl', 'tr', 'bl', 'br'] as const).map(pos => (
        <svg key={pos} className={`folio-corner ${pos}`} width="22" height="22" viewBox="0 0 22 22" fill="none">
          <path d="M1 21V5C1 2.8 2.8 1 5 1H21" stroke="currentColor" strokeWidth="1.4" />
          <path d="M5 17V7C5 5.9 5.9 5 7 5H17" stroke="currentColor" strokeWidth="0.9" opacity="0.55" />
          <polygon points="5,5 8,5 5,8" fill="currentColor" opacity="0.7" />
        </svg>
      ))}
    </div>
  )
}
