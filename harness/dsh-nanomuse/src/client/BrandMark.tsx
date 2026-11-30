import { createElement as h, type ReactNode } from 'react'
import { BRAND_PATHS, BRAND_SIZE } from './brand-asset.js'

/** 显示应用品牌图标，路径与手机、网页共用同一份矢量母版。 */
export function BrandMark({ size = 72, className }: { size?: number; className?: string }): ReactNode {
  return h('svg', {
    width: size,
    height: size,
    viewBox: `0 0 ${BRAND_SIZE} ${BRAND_SIZE}`,
    className: `nm-brand-mark${className ? ` ${className}` : ''}`,
    role: 'img',
    'aria-label': 'Stelby',
    focusable: false,
  },
  h('rect', { width: BRAND_SIZE, height: BRAND_SIZE, rx: BRAND_SIZE * 0.27, fill: '#252744' }),
  ...BRAND_PATHS.map(([d, fill], index) => h('path', { key: index, d, fill, fillRule: 'evenodd' })))
}
