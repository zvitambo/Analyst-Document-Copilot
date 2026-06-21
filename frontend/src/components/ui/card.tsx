import React from 'react'

export type CardProps = React.HTMLAttributes<HTMLDivElement> & {
  children: React.ReactNode
}

export default function Card({ children, className = '', ...props }: CardProps) {
  return (
    <div
      className={
        'mx-auto w-full max-w-md rounded-lg border border-gray-700 bg-white/3 p-6 shadow-sm ' +
        className
      }
      {...props}
    >
      {children}
    </div>
  )
}
