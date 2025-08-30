

import React from "react";

export default function SplashButton({
    children,
    onClick,
    className,
    disabled,
    type
}: {
    children: any;
    onClick?: React.MouseEventHandler<HTMLButtonElement>;
    className?: string;
    disabled?: boolean,
    type?: "button" | "submit" | "reset" | undefined
}) {
    return (
        <button
            type={type}
            style={{
                padding: '15px 30px',
            }}

            className={`${className}
            
            
        relative z-0 flex items-center gap-2 overflow-hidden border-[1px] 
        border-none px-8 py-12 font-semibold
         text-black-300 transition-all duration-500
         
        
      ${disabled ? '' : `  before:absolute before:inset-0
        before:-z-10 before:translate-x-[150%]
        before:translate-y-[150%] before:scale-[2.5]
        before:rounded-[100%] before:bg-blue-500
        before:transition-transform before:duration-1000
        before:content-[""]
        
         hover:scale-105 
        hover:before:translate-x-[0%]
        hover:before:translate-y-[0%]
        
        active:scale-95`}
    

       `}
            onClick={onClick}
            disabled={disabled}
        >

            {children}
        </button>
    );
};

