import { createTheme } from '@mantine/core'
export const theme=createTheme({
 colors:{neutral:['#f8f8f8','#ececec','#d9d9d9','#bcbcbc','#a1a1a1','#777777','#5d5d5d','#424242','#2a2a2a','#0d0d0d']},
 primaryColor:'neutral',primaryShade:{light:9,dark:0},autoContrast:true,
 fontFamily:'Inter, "Helvetica Neue", Arial, system-ui, sans-serif',
 defaultRadius:'md',radius:{xs:'4px',sm:'8px',md:'12px',lg:'16px',xl:'20px'},
 fontSizes:{xs:'12px',sm:'14px',md:'15px',lg:'16px',xl:'18px'},
 headings:{fontFamily:'inherit',fontWeight:'600',sizes:{h1:{fontSize:'28px',lineHeight:'1.2'},h2:{fontSize:'28px',lineHeight:'1.25'},h3:{fontSize:'20px'},h4:{fontSize:'16px'},h5:{fontSize:'15px'}}},
 components:{Button:{defaultProps:{size:'sm',radius:'md'}},ActionIcon:{defaultProps:{radius:'md'}},Paper:{defaultProps:{radius:'md'}},TextInput:{defaultProps:{radius:'md',size:'sm'}},PasswordInput:{defaultProps:{radius:'md',size:'sm'}},Select:{defaultProps:{radius:'md',size:'sm'}},Textarea:{defaultProps:{radius:'md'}},FileInput:{defaultProps:{radius:'md'}},Modal:{defaultProps:{radius:'md',centered:true}},Menu:{defaultProps:{radius:'md'}},Badge:{defaultProps:{radius:'md',variant:'outline'}},SegmentedControl:{defaultProps:{radius:'md'}},Table:{defaultProps:{verticalSpacing:'sm'}}}
})
export default theme
export {theme as catTheme}
