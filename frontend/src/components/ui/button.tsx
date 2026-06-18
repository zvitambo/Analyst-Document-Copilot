import React from 'react'

function cn(...args: Array<string | false | null | undefined>) {
  return args.filter(Boolean).join(' ')
}

export type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'default' | 'ghost'
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'default', children, ...props }, ref) => {
    const base =
      'inline-flex items-center gap-2 rounded-md px-4 py-2 text-sm font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2'

    const styles =
      variant === 'ghost'
        ? 'bg-transparent text-gray-800 hover:bg-gray-100 dark:text-gray-100 dark:hover:bg-gray-800'
        : 'bg-indigo-600 text-white hover:bg-indigo-700 dark:bg-indigo-500 dark:hover:bg-indigo-600'

    return (
      <button ref={ref} className={cn(base, styles, className)} {...props}>
        {children}
      </button>
    )
  }
)

Button.displayName = 'Button'

export default Button
