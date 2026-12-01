import { createElement as h, type ReactNode } from 'react'
import { BRAND_IMAGE } from './brand-asset.js'

/** 显示阿备图标，与手机、网页共用用户确认的母图。 */
export function BrandMark({ size = 72, className }: { size?: number; className?: string }): ReactNode {
  return h('img', {
    width: size,
    height: size,
    src: BRAND_IMAGE,
    alt: '阿备 · abei',
    draggable: false,
    style: { borderRadius: '23%' },
    className: `nm-brand-mark${className ? ` ${className}` : ''}`,
  })
}
