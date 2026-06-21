import React from 'react'

export type LabelProps = React.LabelHTMLAttributes<HTMLLabelElement> & {
  children: React.ReactNode
}

export default function Label({ children, className, ...props }: LabelProps) {
  return (
    <label className={(className ? className + ' ' : '') + 'block text-sm font-medium text-gray-700'} {...props}>
      {children}
    </label>
  )
}
